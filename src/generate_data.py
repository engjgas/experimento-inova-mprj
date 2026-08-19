from __future__ import annotations

import csv
import random
from pathlib import Path


RELEVANT_TEMPLATES = [
    (
        "Contrato emergencial de transporte escolar",
        "O Município de {city} celebrou contratação emergencial de transporte escolar com {supplier}, CNPJ {cnpj}, "
        "no valor de R$ {amount}. O relatório de fiscalização registra ausência de comprovantes da execução das rotas. "
        "Prazo para resposta: {date}.",
    ),
    (
        "Instrumento para condução de alunos em caráter urgente",
        "Ajuste firmado com {supplier}, CNPJ {cnpj}, para condução de estudantes da rede pública. Montante: R$ {amount}. "
        "A contratação ocorreu por dispensa emergencial e não foram localizadas evidências de realização integral do serviço. "
        "O gestor de {city} deve esclarecer até {date}.",
    ),
]

IRRELEVANT_TEMPLATES = [
    ("Contrato de merenda escolar", "Aquisição de gêneros alimentícios no valor de R$ {amount}, com entrega comprovada e aceite definitivo."),
    ("Contrato de transporte escolar", "Serviço regular de transporte escolar no valor de R$ {amount}. As rotas foram executadas e comprovadas."),
    ("Dispensa emergencial de ambulâncias", "Contratação emergencial de ambulâncias no valor de R$ {amount}; faltam comprovantes de uma parcela."),
    ("Relatório de fiscalização", "Fiscalização de transporte escolar identificou atraso pontual; contrato de R$ {amount} com execução comprovada."),
    ("Termo aditivo", "Prorrogação de contrato de limpeza predial no valor de R$ {amount}, sem alteração de escopo."),
    ("Ofício administrativo", "Solicitação de informações sobre manutenção de escolas. Resposta prevista para {date}."),
    ("Ata de reunião", "Reunião sobre mobilidade urbana, transporte coletivo e planejamento orçamentário anual."),
    ("Contrato de tecnologia", "Licenciamento de software educacional no valor de R$ {amount}, com aceite e níveis de serviço atendidos."),
]

CITIES = ["Serra Azul", "Boa Esperança", "Rio Claro", "Vila Nova", "Campo Verde", "Santa Luzia"]
SUPPLIERS = ["Viação Horizonte Ltda.", "Rotas do Saber S.A.", "Mobilidade Escolar Brasil Ltda.", "Expresso Estudantil Ltda."]


def add_ocr_noise(text: str, severity: str, rng: random.Random) -> str:
    if severity == "digital":
        return text
    probability = 0.025 if severity == "scan_medio" else 0.075
    replacements = {"o": "0", "i": "1", "e": "c", "a": "4", "s": "5", "l": "1"}
    chars: list[str] = []
    for char in text:
        if char.lower() in replacements and rng.random() < probability:
            replacement = replacements[char.lower()]
            chars.append(replacement.upper() if char.isupper() else replacement)
        elif char == " " and rng.random() < probability / 3:
            continue
        else:
            chars.append(char)
    return "".join(chars)


def make_document(index: int, relevant: bool, rng: random.Random) -> dict[str, str]:
    quality = rng.choices(["digital", "scan_medio", "scan_ruim"], weights=[0.55, 0.30, 0.15])[0]
    city = rng.choice(CITIES)
    supplier = rng.choice(SUPPLIERS)
    cnpj = f"{rng.randint(10,99)}.{rng.randint(100,999)}.{rng.randint(100,999)}/0001-{rng.randint(10,99)}"
    date = f"{rng.randint(20,28):02d}/08/2026"
    if relevant:
        amount_value = rng.randint(560, 980) * 1000
        amount = f"{amount_value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        title, body = rng.choice(RELEVANT_TEMPLATES)
        label = "1"
        doc_type = rng.choice(["contrato", "dispensa", "relatorio"])
    else:
        amount_value = rng.choice([rng.randint(120, 480), rng.randint(520, 1100)]) * 1000
        amount = f"{amount_value:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        title, body = rng.choice(IRRELEVANT_TEMPLATES)
        label = "0"
        doc_type = rng.choice(["contrato", "oficio", "ata", "relatorio", "aditivo"])

    text = f"{title}. {body.format(city=city, supplier=supplier, cnpj=cnpj, amount=amount, date=date)}"
    if index % 17 == 0:
        text += f" Contato para retorno: analista{index}@exemplo.org. CPF sintético: 123.456.789-00."
    noisy_text = add_ocr_noise(text, quality, rng)
    confidence = {"digital": 0.99, "scan_medio": 0.82, "scan_ruim": 0.62}[quality]
    return {
        "document_id": f"DOC-{index:04d}",
        "document_type": doc_type,
        "source": rng.choice(["protocolo", "sistema_legado", "lote_digitalizado"]),
        "quality": quality,
        "ocr_confidence": f"{confidence:.2f}",
        "text": noisy_text,
        "is_relevant": label,
    }


def generate(output_path: Path, total: int = 240, relevant_count: int = 10, seed: int = 42) -> None:
    rng = random.Random(seed)
    relevant_positions = set(rng.sample(range(total), relevant_count))
    rows = [make_document(index + 1, index in relevant_positions, rng) for index in range(total)]
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    generate(root / "data" / "synthetic_documents.csv")
    print("Amostra sintética criada: 240 documentos, 10 relevantes (4,17%).")

