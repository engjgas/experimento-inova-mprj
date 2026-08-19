# Roteiro de defesa e demonstração

## Mensagem central

> Eu não comecei escolhendo um modelo. Primeiro transformei uma demanda vaga em uma decisão mensurável. Como menos de 5% do acervo é relevante e os usuários sabem o que procuram, propus recuperação direcionada, evidência rastreável e decisão humana.

## Roteiro por slide

1. **Da pergunta vaga à fila auditável:** IA reduz o trabalho braçal; o analista decide.
2. **Problema verificável:** relevância, custo do erro e capacidade humana precisam ser definidos.
3. **Incertezas:** criar conjunto ouro, medir OCR, mapear risco e baseline operacional.
4. **Mudança de proposta:** a informação de prevalência baixa favorece filtros e retrieval-first.
5. **Alternativas:** começar com baseline; aumentar complexidade apenas por ganho medido.
6. **Arquitetura:** preservar original, separar camadas, processar candidatos e registrar linhagem.
7. **POC:** dados sintéticos, 4,17% relevantes, Recall@K e comparação simples versus híbrida.
8. **Resultado:** 9/10 encontrados em 24/240; híbrido empatou; scans ruins são o risco.
9. **Confiança:** gates por slice, citação, operação, privacidade, auditoria e supervisão.
10. **Recomendação:** avançar por 12 semanas com gates e condições explícitas de parada.

## Demonstração em cinco minutos

1. Execute `python -m src.run_experiment`;
2. mostre `outputs/results.json` e confirme amostra, hipótese e regra de decisão;
3. abra `outputs/report.html` e mostre score, evidência e sinalização de revisão;
4. abra `outputs/ranked_results.csv`: o `DOC-0007` é scan ruim recuperado com revisão obrigatória;
5. mostre que o relevante `DOC-0164` ficou na posição 28, fora do Top 24 — evidência concreta de que OCR é o próximo experimento.

## Perguntas prováveis

### “Isso é realmente IA?”

É uma técnica de recuperação de informação/NLP. Deliberadamente não usei um LLM na primeira hipótese porque ele acrescentaria custo e variáveis sem provar o benefício central. A arquitetura permite embeddings, reranking e LLM em candidatos quando superarem o baseline.

### “Por que dados sintéticos?”

Para controlar prevalência e ruído, garantir reprodução e não expor dados. Eles testam a pipeline, não estimam o desempenho real. A próxima etapa é um conjunto ouro estratificado, aprovado e duplamente rotulado.

### “Por que 90%?”

É um gate experimental, não um SLA de produção. O valor definitivo depende do custo de perder cada classe e deve ser combinado com especialistas. Para classes críticas, o mínimo pode ser maior.

### “O híbrido não foi pior?”

Ele empatou em Recall e Precision e ficou ligeiramente abaixo em nDCG. Portanto, o experimento não justifica complexidade adicional. Isso é um resultado útil: começo pelo baseline e investigo o gargalo observado, que foi scan ruim.

### “Como escalar para 500 mil documentos?”

Processamento assíncrono em lote, original imutável, extração incremental e índice de busca. OCR e LLM mais caros seriam seletivos. Dimensionamento e custo só devem ser fechados depois do inventário por formato, tamanho e qualidade.

### “Como proteger dados sensíveis?”

Finalidade e minimização, identidade e menor privilégio, rede privada, criptografia, retenção, segredos em cofre e conteúdo fora de logs. PII é mascarada quando não é necessária. Documento nunca é instrução e o modelo não executa ações.

### “O que foi feito por você e pela IA?”

A IA acelerou estrutura, código e revisão. Eu defini hipótese, dados, métricas, arquitetura, pesos, testes, gates e interpretação; executei e validei os resultados. Consigo explicar e alterar cada parte da implementação.

### “Qual tecnologia você escolheria?”

Para a POC, Python e scikit-learn por reprodutibilidade. Para o piloto, eu escolheria serviços depois de segurança, infraestrutura homologada e benchmark. A decisão pode resultar em stack gerenciada, open source ou terceiro, desde que cumpra os mesmos gates.

### “E se o requisito mudar?”

Atualizo a especificação de busca, conjunto ouro e métricas; reexecuto o benchmark. Como ingestão, OCR, indexação, extração e interface estão separados, uma mudança não exige refazer toda a solução.

## Frases a evitar

- “O modelo tem 90% de acurácia.” O resultado é 90% de `Recall@24` em amostra sintética.
- “A solução está pronta.” A POC apoia uma hipótese e identifica o próximo risco.
- “A IA decidiu quais são relevantes.” O ranking priorizou; os rótulos representam validação humana.
- “Escolhi a cloud X.” A infraestrutura permanece aberta até requisitos e benchmark.
