# Uso de Inteligência Artificial na elaboração

Ferramentas de IA foram utilizadas como apoio de desenvolvimento para propor estrutura inicial, revisar clareza, sugerir testes e acelerar a documentação e a apresentação.

As decisões que permaneceram sob responsabilidade do autor incluem:

- reenquadrar classificação genérica como recuperação direcionada;
- escolher a hipótese, a prevalência e o recorte da amostra;
- adotar Recall@K como métrica principal e explicitar por que acurácia é inadequada;
- selecionar e combinar baseline lexical, TF-IDF de palavras, n-gramas de caracteres e regras;
- definir a regra de decisão, os riscos, os gates e a recomendação;
- executar, inspecionar e interpretar criticamente o resultado, inclusive o empate do híbrido com o baseline;
- revisar os limites da amostra sintética e não extrapolar o resultado para produção.

Componentes reutilizados:

- `scikit-learn`: TF-IDF e similaridade de cosseno;
- biblioteca padrão do Python: geração determinística, CSV, expressões regulares, hash, JSON e HTML.

Validações realizadas:

- execução completa da pipeline;
- testes unitários de mascaramento, moeda brasileira e regras;
- inspeção das métricas e do ranking;
- verificação de que o resultado exportado contém texto minimizado, não o CPF/e-mail sintéticos originais;
- revisão do relatório HTML e da apresentação.

A IA não é dependência de execução desta POC. Não há chamada a API generativa, credencial, agente autônomo ou código produzido em tempo real.
