# Análise de dados Pix

Execute a partir da raiz do projeto, com pandas, pyarrow e requests instalados:

```bash
.venv/bin/python src/main.py --local
.venv/bin/python src/main.py --local --tema estados
```

Sem `--local`, o programa consulta a API configurada em `src/ingestion/get_data.py`.
Essa consulta está limitada a 500 registros de uma competência; os resultados
descrevem somente a base disponível.

As funções de `src/analisys/` estão divididas em `municipios.py`,
`regioes.py`, `estados.py`, `pagadores.py`, `ticket.py` e `comparacoes.py`. O catálogo explícito
em `__init__.py` define o que será executado. Para adicionar uma análise,
crie uma função que receba e retorne um DataFrame e registre-a no tema adequado.
As funções podem ser importadas de `analisys` com `src` no caminho de módulos Python.

Os resultados são salvos em `data/processed/analises/<tema>/<funcao>.parquet`.
Arquivos antigos diretamente em `data/processed/` não são removidos nem atualizados.
O notebook `notebook/exploration.ipynb` permanece como registro da exploração original.

O ticket médio usa valor total pago dividido pela quantidade total de pagamentos,
sem somar recebimentos. Sem transações, retorna valor ausente. `QT_PES_Total`
soma pagadores PF e PJ, não população nem quantidade de Pix. As análises antigas
`UsoTotalPF` e `UsoTotalPJ` somam participações como pagador e recebedor, podendo
contar duas pontas da mesma transação. As funções pressupõem uma competência
e uma linha por município; não deduplicam pessoas entre municípios ou períodos.

As novas tabelas incluem:

- `municipios/saldo_por_municipio`: valor recebido menos pago; saldo positivo indica recebimentos maiores que pagamentos na base.
- `municipios/comparacao_pf_pj_por_municipio` e `regioes/comparacao_pf_pj_por_regiao`: valores e quantidades de PF/PJ, proporções entre 0 e 1 e tickets por papel. Pagamentos e recebimentos são calculados separadamente. O ranking usa valor total pago.
- `ticket/ticket_medio_por_municipio`: tickets PF, PJ e total para pagamentos e recebimentos, ordenados pelo ticket total pago.
- `pagadores/frequencia_pagamentos_por_pagador`: quantidade de pagamentos dividida pelos respectivos pagadores PF, PJ e total, ordenada pela frequência total. Não mede uso por habitante.

Cada nome acima corresponde a um arquivo `.parquet`. As razões com denominador
zero, negativo ou ausente retornam valor ausente. Tickets e proporções regionais
são calculados após somar valores e quantidades, sem fazer média de médias municipais.
Os rankings de estados e municípios identificam os maiores valores da base disponível;
não incluem um mapa cartográfico. Outliers, KPIs nacionais e dashboard ficam fora deste escopo.

Veja o andamento dos objetivos em [obj.md](docs/obj.md).

Para validar agregação estadual, ticket e o catálogo de análises:

```bash
.venv/bin/python -m unittest discover -s tests -v
```
