# Decisões técnicas e caminho para produção

## 1. Reenquadramento do problema

A frase “ler os documentos e indicar o que merece atenção” ainda não constitui um critério verificável. A iniciativa deve começar pela decisão que o usuário precisa apoiar: quais tipos de documento procura, quais campos ou relações importam, qual o custo de perder um caso e quanto consegue revisar.

A nova informação — menos de 5% relevantes e busca conhecida — muda a proposta de classificação genérica para **recuperação direcionada com extração estruturada e evidência**.

## 2. Alternativas e trade-offs

| Alternativa | Vantagens | Limitações | Uso recomendado |
|---|---|---|---|
| Metadados, regras e busca lexical | barata, rápida, auditável | perde paráfrases e depende de OCR | baseline obrigatório |
| Busca híbrida + reranker | melhora cobertura semântica | custo, tuning e explicação mais difíceis | testar se baseline falhar |
| RAG/LLM em candidatos | extrai campos e sintetiza com citação | alucinação, privacidade, custo | somente após shortlist |
| LLM em todo o acervo | flexível | exposição e custo altos; difícil avaliar | não iniciar por aqui |
| Solução de terceiro | acelera capacidades maduras | lock-in, residência e auditabilidade | benchmark com critérios do MPRJ |

## 3. Arquitetura de alto nível

```mermaid
flowchart TD
    A[Fontes e acervo imutável] --> B[Ingestão e quarentena]
    B --> C[OCR e qualidade]
    C --> D[Gateway de privacidade]
    D --> E[Metadados e índice híbrido]
    E --> F[Extração em candidatos]
    F --> G[Bancada do analista]
    G --> H[Feedback, auditoria e métricas]
```

Decisões: preservar o original; separar extração, recuperação e geração; limitar modelos generativos à lista candidata; retornar fonte e posição de toda evidência; manter a decisão humana; versionar OCR, índice, regras, prompt/modelo e resultados.

Pontos em aberto: infraestrutura homologada; residência e retenção; OCR por família documental; necessidade de vector store; modelo local ou gerenciado; integração com identidade e sistemas do MPRJ; SLA e recuperação de desastre.

## 4. Avaliação e gates

O conjunto ouro deve ser amostrado por fonte, tipo, período, idioma e qualidade, com dois especialistas e adjudicação. Métricas:

- recuperação: Recall@K, Precision@K e carga de revisão;
- evidência: precisão da citação e cobertura da resposta pela fonte;
- extração: exact match/F1 por campo;
- operação: tempo por documento, latência, custo e taxa de falha;
- humano: concordância, overrides, tempo e utilidade percebida;
- segurança: exposição de PII, acessos indevidos e resultados adversariais.

Gate sugerido para o piloto, a validar com a área: recall mínimo por classe crítica, 100% das afirmações com citação, nenhuma decisão autônoma e capacidade de revisão compatível com a equipe. Médias não podem esconder desempenho ruim em scans ou classes raras.

## 5. Segurança e supervisão

- finalidade, base legal, classificação e minimização antes do desenho final;
- identidade corporativa, menor privilégio, segregação, criptografia e rede privada;
- segredos em cofre; sem conteúdo sensível em logs ou telemetria;
- PII detectada e mascarada antes de modelos que não precisem dela;
- proteção contra prompt injection: documento é dado, nunca instrução; ferramentas com allowlist e sem ação autônoma;
- trilha imutável de origem, hash, transformações, versões, consulta, usuário, decisão e feedback;
- baixa qualidade, conflito ou campo obrigatório ausente direcionam para revisão;
- testes de abuso, vazamento, viés, direitos dos titulares e plano de incidente.

## 6. Plano de 12 semanas

1. Semanas 1–2: mapear decisões, taxonomia, risco e conjunto ouro;
2. semanas 3–5: benchmark de OCR, baseline e recuperação semântica;
3. semanas 6–8: extração, citações e bancada de revisão;
4. semanas 9–10: shadow mode com grupo restrito;
5. semanas 11–12: medir valor, risco e decidir continuar, adaptar ou encerrar.

Recomendação: avançar para esses experimentos com gates explícitos. Não aprovar ainda processamento irrestrito das 500 mil peças nem aquisição de plataforma.

