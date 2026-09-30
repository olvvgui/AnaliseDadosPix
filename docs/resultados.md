# O que o primeiro mês do Pix mostra

Resultados calculados a partir do snapshot real de **202011**, coletado em **30/09/2026**. É uma leitura descritiva da base disponível, sem certificação externa de cobertura nacional.

## Quantidade e valor contam histórias diferentes

A base soma **27.614.588 pagamentos**, que movimentaram **R$ 25.086.241.986,81**. O ticket médio ponderado é **R$ 908,44**.

- PF corresponde a **91,83% dos pagamentos**, mas **50,85% do valor pago**.
- O ticket PF é **R$ 503,05**; o ticket PJ é **R$ 5.467,86**.
- Assim, a predominância de PF em quantidade não se traduz na mesma predominância em valor. A composição PF/PJ deve acompanhar qualquer comparação de volume.

Isso não identifica a finalidade de cada transferência: os agregados municipais não permitem concluir que um pagamento específico foi consumo, transferência pessoal ou atividade empresarial.

## Concentração territorial

São Paulo lidera o ranking estadual da base com **R$ 8,16 bilhões pagos**, aproximadamente **32,52%** do valor observado. Minas Gerais, Rio de Janeiro, Paraná e Santa Catarina vêm a seguir.

Esse é um ranking absoluto. Sem ajustar por população, atividade econômica ou tamanho da base de pagadores, não se pode interpretar maior volume como maior adoção relativa. A frequência municipal por pagador, disponível no painel, responde a uma pergunta diferente.

## Extremos que merecem investigação

O método de Z robusto identifica **181 municípios** com valor pago ou ticket fora do padrão estadual definido. Há **5.567 municípios avaliáveis** por medida no snapshot; o DF possui um único município e não atende ao mínimo de oito. A linha sem localização não tem grupo estadual de referência.

O sinal serve para priorizar investigação. Não confirma fraude, erro de coleta ou desempenho superior. Municípios com funções econômicas específicas podem produzir extremos legítimos. O painel mantém a referência estadual original quando os filtros são aplicados.

## Consistência e cobertura

- 5.569 registros: 5.568 códigos municipais e uma linha sem localização.
- 27 UFs presentes, sem duplicatas de município/competência nos registros identificados.
- Pagamentos e recebimentos somam o mesmo valor neste snapshot, dentro da precisão numérica utilizada.
- A consulta foi feita sem `$top`, mas não houve confronto com uma lista externa de municípios esperados para a competência.

A igualdade entre entradas e saídas e a presença de todas as UFs são verificações úteis; nenhuma delas, sozinha, certifica completude nacional.

## Como conferir

```bash
python -m src.main --local
python -m src.reporting.build
```

O consolidado está em [`dashboard.csv`](dashboard.csv); as tabelas detalhadas são geradas em `data/processed/analises/202011/`. Consulte a [metodologia](metodologia.md) e os [metadados da coleta](../data/sample/metadados.json).

Novembro de 2020 corresponde ao início de operação do Pix. Os resultados não devem ser extrapolados para a utilização atual nem usados como uma série de crescimento.
