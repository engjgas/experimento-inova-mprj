from __future__ import annotations

import csv
import html
import json
from pathlib import Path

from src.generate_data import generate
from src.pipeline import QuerySpec, metrics, rank_documents, slice_recall


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "synthetic_documents.csv"
OUTPUT_DIR = ROOT / "outputs"


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def write_csv(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def build_html(ranked: list[dict[str, object]], result: dict[str, object], top_k: int) -> str:
    cards = []
    for rank, item in enumerate(ranked[:top_k], start=1):
        state = "relevante" if int(item["is_relevant"]) else "não relevante"
        review = "revisão obrigatória" if item["needs_human_review"] else "revisão padrão"
        cards.append(
            f"<article><div class='rank'>#{rank} · {html.escape(str(item['document_id']))} · {state}</div>"
            f"<h3>{html.escape(str(item['document_type']).title())}</h3>"
            f"<p><strong>Evidência:</strong> {html.escape(str(item['evidence']))}</p>"
            f"<p class='meta'>score {float(item['hybrid_score']):.3f} · OCR {float(item['ocr_confidence']):.2f} · {review}</p></article>"
        )
    hybrid = result["hybrid"]
    return f"""<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>POC — Recuperação direcionada</title>
<style>body{{font:16px Arial;margin:0;background:#f5f7fa;color:#102033}}header{{background:#071f33;color:white;padding:32px 6vw}}main{{max-width:1050px;margin:24px auto;padding:0 20px}}.metrics{{display:flex;gap:16px;flex-wrap:wrap}}.metric,article{{background:white;border-radius:12px;padding:18px;box-shadow:0 3px 14px #0001}}.metric strong{{font-size:32px;color:#1261a0}}article{{margin:12px 0}}.rank,.meta{{color:#526579}}h1{{margin:0 0 8px}}h3{{margin:6px 0}}</style></head><body>
<header><h1>Recuperação direcionada com evidência</h1><p>Experimento sintético — apoio à análise humana, sem decisão autônoma.</p></header><main>
<section class='metrics'><div class='metric'><strong>{hybrid['recall_at_k']:.0%}</strong><br>Recall@{top_k}</div>
<div class='metric'><strong>{hybrid['precision_at_k']:.1%}</strong><br>Precisão na fila</div>
<div class='metric'><strong>{result['review_reduction']:.0%}</strong><br>Acervo fora da primeira fila</div></section>
<h2>Fila priorizada e rastreável</h2>{''.join(cards)}</main></body></html>"""


def main() -> None:
    generate(DATA_PATH)
    rows = load_rows(DATA_PATH)
    spec = QuerySpec(
        text="contrato emergencial de transporte escolar acima de R$ 500 mil sem comprovação da execução do serviço",
        desired_types=("contrato", "dispensa", "relatorio"),
        minimum_amount=500_000.0,
    )
    ranked = rank_documents(rows, spec)
    top_k = round(len(rows) * 0.10)
    result = {
        "hypothesis": "Uma abordagem de recuperação direcionada recupera pelo menos 90% dos documentos relevantes nos 10% mais bem classificados, com evidência rastreável.",
        "dataset": {"documents": len(rows), "relevant": sum(int(row["is_relevant"]) for row in rows), "synthetic": True},
        "query": spec.text,
        "keyword_baseline": metrics(ranked, "keyword_score", top_k),
        "hybrid": metrics(ranked, "hybrid_score", top_k),
        "recall_by_quality": slice_recall(ranked, top_k),
        "review_reduction": round(1 - top_k / len(rows), 4),
        "decision_rule": "Hipótese apoiada se Recall@K >= 0,90; a decisão de relevância permanece humana.",
    }
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "results.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    write_csv(OUTPUT_DIR / "ranked_results.csv", ranked)
    (OUTPUT_DIR / "report.html").write_text(build_html(ranked, result, top_k), encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
