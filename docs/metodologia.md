# Metodologia

## Unidade de observação

Um registro por código de município e competência `AnoMes`, além de registros de localização não informada. Valores estão em reais nominais. O snapshot representa 202011, coletado em 30/09/2026; revisões posteriores do BCB podem produzir valores diferentes.

A API fornece agregados. Não há identificação individual de transações ou usuários no dataset. O código IBGE identifica municípios; o nome sozinho não é uma chave segura.

## Indicadores

| Indicador | Cálculo |
|---|---|
| Pago | `VL_PagadorPF + VL_PagadorPJ` |
| Recebido | `VL_RecebedorPF + VL_RecebedorPJ` |
| Pagamentos | `QT_PagadorPF + QT_PagadorPJ` |
| Ticket pago | soma de Pago / soma de Pagamentos |
| Participação PF em valor | soma de `VL_PagadorPF` / soma de Pago |
| Participação PF em quantidade | soma de `QT_PagadorPF` / soma de Pagamentos |
| Saldo | Recebido − Pago |
| Pagamentos/pagador municipal | Pagamentos / (`QT_PES_PagadorPF + QT_PES_PagadorPJ`) |

Não se somam pagamentos e recebimentos para obter um total de Pix distintos. As funções históricas `UsoTotalPF/PJ` medem participações nas duas pontas e são mantidas no catálogo, mas não são usadas como quantidade de pagamentos no dashboard.

Denominadores não positivos ou ausentes produzem valores ausentes. A soma de uma medida com observações ausentes pode ser parcial; o dashboard explicita quando o recorte contém medidas ausentes. A ingestão preserva esses nulos, rejeita negativos e contagens fracionárias. Os valores monetários usam ponto flutuante, adequado para análise agregada, sem promessa de exatidão contábil centavo a centavo.

Pessoas não são habitantes. Não se somam contagens de pessoas entre meses como se fossem usuários únicos de todo o período. Não é calculada frequência nacional de usuários deduplicados.

## Detecção de outliers

Aplicada separadamente ao valor total pago e ao ticket médio pago, dentro de cada UF e competência:

1. Transformar a medida com `log1p(x)` para reduzir assimetria.
2. Calcular a mediana do grupo e o MAD: mediana dos desvios absolutos em relação à mediana.
3. Calcular `score = 0,67448975 × (log1p(x) − mediana) / MAD`.
4. Sinalizar `abs(score) > 3,5`.

Somente grupos com pelo menos oito valores válidos e MAD positivo são avaliados. Cada medida tem sua própria condição de avaliação. Valor ou ticket extremo gera o sinal combinado; pequenos grupos, ausência de UF e dispersão zero não recebem classificação artificial.

A referência estadual é calculada antes dos filtros visuais. Filtros não transformam um município no seu próprio grupo de comparação. Os scores descrevem a base disponível, que pode ser parcial. Outliers não são erros confirmados nem indícios de fraude; centros econômicos e diferenças de composição podem explicar extremos.

## Cobertura e rastreabilidade

O snapshot veio de uma única requisição, com `AnoMes eq 202011`, sem `$top`. A consulta e o instante UTC estão em `data/sample/metadados.json`. O hash do arquivo está em `data/sample/SHA256SUMS`.

A auditoria local verifica competência, chave municipal única, campos obrigatórios, tipos e sinais das medidas. Há 27 UFs, 5.568 códigos municipais e uma linha sem localização. Isso não certifica que todos os municípios esperados constam da resposta. A igualdade entre totais pagos e recebidos é uma checagem de consistência, não uma prova de completude.

KPIs consolidados estão implementados; a interface usa o rótulo “base coletada”. O rótulo “total nacional validado” dependeria de confrontar a lista de municípios da competência com uma referência externa e investigar ausências. Essa certificação não foi realizada.

## Reprodução e decisões de interface

`python -m src.main --local` gera as tabelas por competência. `python -m src.reporting.build` gera o painel e seu CSV consolidado. O snapshot e o painel são estáticos; nenhuma coleta é disparada quando alguém abre o HTML.

O cartograma é uma grade de UFs com posições esquemáticas e escala de cor logarítmica; não é uma malha geográfica. Os rankings e a tabela permitem consulta exata dos valores. O painel usa português brasileiro, navegação por teclado, rótulos para filtros, estados vazios e layout responsivo. Dados interpolados são escapados; exportações CSV neutralizam prefixos de fórmulas.

## O que não se pode concluir

- Crescimento, sazonalidade ou causalidade a partir de uma única competência.
- Adoção por habitante sem uma base populacional compatível.
- Cobertura nacional certificada apenas por haver 27 UFs.
- Fraude a partir de um escore estatístico.
- Toda a atividade econômica municipal a partir do saldo Pix.
