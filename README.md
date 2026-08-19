# Experimento de Recuperação Direcionada — Inova_MPRJ

## 1. Objetivo

Este projeto apresenta uma Prova de Conceito (PoC) para avaliar uma abordagem de recuperação e priorização de documentos potencialmente relevantes em um grande acervo documental.

A solução foi desenvolvida como experimento técnico para o desafio de Especialista em Tecnologia & IA do Inova_MPRJ.

O objetivo não é tomar decisões automaticamente, mas:

- localizar documentos potencialmente relevantes;
- priorizar os documentos para análise;
- apresentar evidências que expliquem por que um documento foi recuperado;
- reduzir o volume inicial de documentos que precisa ser revisado por uma pessoa;
- preservar rastreabilidade durante o processamento.

A decisão final de relevância permanece humana.

---

## 2. Hipótese

A hipótese testada foi:

> Uma abordagem de recuperação direcionada recupera pelo menos 90% dos documentos relevantes nos 10% mais bem classificados, com evidência rastreável.

Na amostra utilizada:

- 240 documentos foram gerados;
- 10 documentos foram definidos como relevantes;
- os 10% melhores resultados correspondem a 24 documentos.

Portanto, o critério principal utilizado foi:

**Recall@24 >= 90%**

---

## 3. Dados utilizados

O experimento utiliza exclusivamente dados sintéticos.

Isso foi escolhido para permitir:

- controle das variáveis do experimento;
- reprodução dos resultados;
- criação controlada de documentos relevantes e irrelevantes;
- simulação de diferentes qualidades documentais;
- evitar exposição de dados institucionais reais.

### Amostra

| Característica | Valor |
|---|---:|
| Documentos | 240 |
| Documentos relevantes | 10 |
| Documentos não relevantes | 230 |
| Percentual relevante | 4,17% |
| Top-K avaliado | 24 |

A proporção de documentos relevantes é compatível com a informação recebida durante o desafio de que menos de 5% do acervo real seria considerado relevante.

### Tipos de qualidade simulados

Os documentos são classificados como:

- `digital`
- `scan_medio`
- `scan_ruim`

A geração utiliza pesos aproximados de:

- 55% digital;
- 30% scan médio;
- 15% scan ruim.

Esses valores são utilizados como pesos de sorteio e podem variar na amostra gerada.

---

## 4. Simulação de qualidade documental e OCR

O experimento não executa OCR real.

Em vez disso, o arquivo `generate_data.py` simula diferentes níveis de qualidade de extração de texto.

### Qualidade digital

O texto é mantido sem alterações artificiais.

Confiança simulada:

`0,99`

### Scan médio

São introduzidos pequenos ruídos artificiais no texto.

Confiança simulada:

`0,82`

### Scan ruim

É introduzida uma quantidade maior de alterações artificiais no texto.

Confiança simulada:

`0,62`

Essa simulação permite investigar uma hipótese importante:

> A qualidade da extração de texto pode afetar a capacidade de recuperar documentos relevantes.

---

## 5. Privacidade

Os dados utilizados são sintéticos.

Além disso, o pipeline possui uma etapa de minimização de algumas informações pessoais simuladas, como:

- CPF;
- e-mail.

Exemplo:

`123.456.789-00`

é transformado em:

`[CPF_REMOVIDO]`

Essa abordagem é apenas uma demonstração técnica.

Em uma solução real seriam necessários controles adicionais de segurança, privacidade, acesso, criptografia, auditoria e retenção de dados.

---

## 6. Estrutura do projeto

```text
Repositorio_Experimento_Inova_MPRJ/
│
├── data/
│   └── synthetic_documents.csv
│
├── docs/
│
├── outputs/
│   ├── ranked_results.csv
│   ├── report.html
│   └── results.json
│
├── src/
│   ├── __init__.py
│   ├── generate_data.py
│   ├── pipeline.py
│   └── run_experiment.py
│
├── tests/
│   └── test_pipeline.py
│
├── .gitignore
├── README.md
└── requirements.txt