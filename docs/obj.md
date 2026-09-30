# Objetivos e entregas

> Analisar a distribuição e o perfil de uso do Pix por município brasileiro, comparando volume financeiro, quantidade de transações e participação de pessoas físicas e jurídicas.

| Objetivo original | Entrega | Situação |
|---|---|---|
| Mapear estados e municípios com maior valor | Rankings decrescentes, tabela municipal e cartograma esquemático de UFs | Implementado; sem malha cartográfica |
| Comparar PF e PJ | Valores, quantidades, proporções e tickets por município/região | Implementado |
| Calcular ticket médio | Razão entre somas, por papel e tipo de pessoa | Implementado |
| Identificar maior uso por habitantes/pagadores | Pagamentos por pagador municipal com `QT_PES` | Implementado por pagador; por habitante exige população |
| Ranking estadual | Valor pago, recebido e quantidades de pagamentos/recebimentos | Implementado |
| Equilíbrio financeiro municipal | Saldo recebido menos pago, restrito aos fluxos Pix | Implementado |
| Comparar regiões | Totais e participação PF/PJ, tickets ponderados | Implementado |
| Encontrar outliers estaduais | Z robusto de valor e ticket em log1p, por UF/competência | Implementado |
| KPIs nacionais | Indicadores consolidados de volume, quantidade e PF/PJ | Cálculos implementados; cobertura nacional não certificada |
| Dashboard com filtros | HTML offline com competência, região, UF, município e exportação CSV | Implementado |

## Engenharia e reprodução

- Ingestão parametrizável, JSON original, Parquet enriquecido e metadados por coleta.
- Competência `AnoMes` preservada e validada; análises executadas separadamente por mês.
- Consulta sem limite explícito disponível; não usa `$skip`, pois a API declara o recurso não paginável.
- Duplicatas por município/mês rejeitadas e localizações desconhecidas preservadas.
- Snapshot real de 202011, obtido sem `$top`, disponível offline em `data/sample/`.
- Dependências declaradas, testes automatizados e CI em duas versões de Python.
- README com captura real do painel, resultados, metodologia e limitações.

## Limites mantidos explicitamente

A coleta inclui 27 UFs, mas não foi certificada contra uma referência municipal da competência. Os KPIs são rotulados como totais da base coletada. Não há base populacional, certificação de usuários únicos entre municípios/períodos, diagnóstico de fraude ou conclusões temporais na demonstração de uma única competência.

`QT_*` representa transações; `QT_PES_*`, pessoas/entidades no papel indicado. Por exemplo, dez pagamentos feitos pela mesma pessoa aumentam a contagem de transações em dez, não a quantidade de pagadores em dez.

## Onde começar

- [Dashboard](dashboard.html): baixar e abrir no navegador.
- [Resultados](resultados.md): leituras do snapshot e suas ressalvas.
- [Metodologia](metodologia.md): fórmulas, outliers e qualidade.
- [Dataset](dataset_pix_municipios.md): campos e comandos de coleta.
