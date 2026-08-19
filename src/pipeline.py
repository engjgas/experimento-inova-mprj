from __future__ import annotations

import hashlib
import math
import re
import unicodedata
from dataclasses import dataclass
from typing import Iterable

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


PIPELINE_VERSION = "0.1.0"
CPF_RE = re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
MONEY_RE = re.compile(r"R\$\s*([\d\.]+,\d{2})", re.IGNORECASE)
DATE_RE = re.compile(r"\b([0-3]\d/[01]\d/20\d{2})\b")


@dataclass(frozen=True)
class QuerySpec:
    text: str
    desired_types: tuple[str, ...]
    minimum_amount: float


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char)).lower()


def minimize_pii(text: str) -> str:
    return EMAIL_RE.sub("[EMAIL_REMOVIDO]", CPF_RE.sub("[CPF_REMOVIDO]", text))


def parse_amount(text: str) -> float | None:
    match = MONEY_RE.search(text)
    if not match:
        return None
    return float(match.group(1).replace(".", "").replace(",", "."))


def rule_score(text: str, document_type: str, spec: QuerySpec) -> float:
    content = normalize(text)
    signals = [
        any(term in content for term in ("transporte escolar", "conducao de estudantes", "conducao de alunos")),
        any(term in content for term in ("emergencial", "urgente", "dispensa")),
        any(term in content for term in ("ausencia de comprovantes", "nao foram localizadas evidencias", "faltam comprovantes", "nao comprovado")),
        document_type in spec.desired_types,
    ]
    amount = parse_amount(text)
    amount_signal = amount is not None and amount >= spec.minimum_amount
    weights = [0.28, 0.20, 0.27, 0.10, 0.15]
    return sum(weight for signal, weight in zip([*signals, amount_signal], weights) if signal)


def keyword_baseline(text: str) -> float:
    content = normalize(text)
    terms = ["transporte escolar", "emergencial", "ausencia de comprovantes", "r$"]
    return sum(term in content for term in terms) / len(terms)


def evidence_span(text: str, query: str) -> tuple[str, int, int]:
    sentences = [part.strip() for part in re.split(r"(?<=[.!?])\s+", text) if part.strip()]
    query_terms = {term for term in re.findall(r"\w+", normalize(query)) if len(term) > 3}
    if not sentences:
        return "", 0, 0
    best = max(sentences, key=lambda sentence: len(query_terms & set(re.findall(r"\w+", normalize(sentence)))))
    start = text.find(best)
    return best, start, start + len(best)


def rank_documents(rows: list[dict[str, str]], spec: QuerySpec) -> list[dict[str, object]]:
    texts = [minimize_pii(row["text"]) for row in rows]
    word_vectorizer = TfidfVectorizer(strip_accents="unicode", ngram_range=(1, 2), min_df=1, sublinear_tf=True)
    char_vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), min_df=1, sublinear_tf=True)
    word_matrix = word_vectorizer.fit_transform([*texts, spec.text])
    char_matrix = char_vectorizer.fit_transform([*texts, spec.text])
    word_scores = cosine_similarity(word_matrix[:-1], word_matrix[-1]).ravel()
    char_scores = cosine_similarity(char_matrix[:-1], char_matrix[-1]).ravel()

    ranked: list[dict[str, object]] = []
    for index, row in enumerate(rows):
        rules = rule_score(texts[index], row["document_type"], spec)
        hybrid = 0.35 * float(word_scores[index]) + 0.30 * float(char_scores[index]) + 0.35 * rules
        evidence, start, end = evidence_span(texts[index], spec.text)
        amount = parse_amount(texts[index])
        date_match = DATE_RE.search(texts[index])
        ocr_confidence = float(row["ocr_confidence"])
        safe_metadata = {key: value for key, value in row.items() if key != "text"}
        ranked.append(
            {
                **safe_metadata,
                "text": texts[index],
                "keyword_score": round(keyword_baseline(texts[index]), 6),
                "word_score": round(float(word_scores[index]), 6),
                "char_score": round(float(char_scores[index]), 6),
                "rule_score": round(rules, 6),
                "hybrid_score": round(hybrid, 6),
                "extracted_amount": amount,
                "extracted_deadline": date_match.group(1) if date_match else None,
                "evidence": evidence,
                "evidence_start": start,
                "evidence_end": end,
                "content_sha256": hashlib.sha256(row["text"].encode("utf-8")).hexdigest(),
                "pipeline_version": PIPELINE_VERSION,
                "needs_human_review": ocr_confidence < 0.75 or amount is None,
            }
        )
    return sorted(ranked, key=lambda item: float(item["hybrid_score"]), reverse=True)


def metrics(ranked: list[dict[str, object]], score_key: str, top_k: int) -> dict[str, float]:
    ordered = sorted(ranked, key=lambda item: float(item[score_key]), reverse=True)
    relevant_total = sum(int(item["is_relevant"]) for item in ordered)
    selected = ordered[:top_k]
    true_positives = sum(int(item["is_relevant"]) for item in selected)
    recall = true_positives / relevant_total if relevant_total else 0.0
    precision = true_positives / top_k if top_k else 0.0
    reciprocal_rank = 0.0
    dcg = 0.0
    for rank, item in enumerate(ordered, start=1):
        if int(item["is_relevant"]):
            if reciprocal_rank == 0.0:
                reciprocal_rank = 1.0 / rank
            if rank <= top_k:
                dcg += 1.0 / math.log2(rank + 1)
    ideal = sum(1.0 / math.log2(rank + 1) for rank in range(1, min(relevant_total, top_k) + 1))
    return {
        "top_k": float(top_k),
        "recall_at_k": round(recall, 4),
        "precision_at_k": round(precision, 4),
        "mrr": round(reciprocal_rank, 4),
        "ndcg_at_k": round(dcg / ideal if ideal else 0.0, 4),
        "true_positives": float(true_positives),
    }


def slice_recall(ranked: Iterable[dict[str, object]], top_k: int) -> dict[str, float]:
    selected_ids = {str(item["document_id"]) for item in list(ranked)[:top_k]}
    all_rows = list(ranked)
    result: dict[str, float] = {}
    for quality in ("digital", "scan_medio", "scan_ruim"):
        relevant_ids = {str(item["document_id"]) for item in all_rows if item["quality"] == quality and int(item["is_relevant"])}
        result[quality] = round(len(relevant_ids & selected_ids) / len(relevant_ids), 4) if relevant_ids else 1.0
    return result
