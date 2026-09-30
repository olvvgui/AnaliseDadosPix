# Pix em perspectiva

**Onde o Pix movimenta mais — e o que o perfil de pagadores e recebedores revela sobre cada município.**

[![Qualidade](https://github.com/olvvgui/AnaliseDadosPix/actions/workflows/ci.yml/badge.svg)](https://github.com/olvvgui/AnaliseDadosPix/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Fonte](https://img.shields.io/badge/Dados-Banco_Central-147965)
![Execução](https://img.shields.io/badge/Dashboard-offline-53634A)

Um projeto de análise de dados de ponta a ponta: **API pública → validação → indicadores → dashboard interativo**. Combina engenharia de dados em Python, análise estatística e comunicação visual para explorar a distribuição municipal do Pix.

![Dashboard Pix em perspectiva com indicadores, rankings e comparação PF/PJ](docs/assets/dashboard.png)

**[Resultados](docs/resultados.md)** · **[Metodologia](docs/metodologia.md)** · **[Dicionário de dados](docs/dataset_pix_municipios.md)** · **[Objetivos](docs/obj.md)**

## Veja em um minuto

Baixe ou clone o repositório e **abra [`docs/dashboard.html`](docs/dashboard.html) no navegador**. O painel já está pronto: não precisa de Python, servidor, login ou conexão com a internet. No GitHub, o link exibe o arquivo; faça o download para interagir.

- Filtros combinados por competência, região, UF e município.
- Indicadores de valor pago, quantidade de pagamentos e ticket ponderado.
- Rankings de estados, comparação regional e participação PF/PJ.
- Cartograma esquemático de UFs, com seleção por clique.
- Tabela municipal com saldo, pagamentos por pagador e outliers estaduais.
- Exportação do recorte em CSV e metodologia disponível no próprio painel.

## O que os dados mostram

O snapshot de **novembro de 2020**, obtido em 30/09/2026, reúne **5.569 registros: 5.568 códigos municipais e uma linha sem localização**, com presença nas 27 UFs. A consulta não aplicou `$top`.

| Indicador da base coletada | Resultado |
|---|---:|
| Valor pago, PF + PJ | R$ 25,09 bilhões |
| Quantidade de pagamentos | 27,61 milhões |
| Ticket médio ponderado | R$ 908,44 |
| Participação PF no valor pago | 50,85% |
| Participação PF na quantidade de pagamentos | 91,83% |

**Leitura:** PF representa a maior parte da quantidade de pagamentos, mas cerca de metade do valor. Isso mostra por que comparar somente contagens esconde diferenças de ticket entre PF e PJ. Os cálculos podem ser reproduzidos a partir do snapshot; veja [resultados e limites](docs/resultados.md).

> Estes são totais da **base coletada**, não uma certificação de cobertura nacional. A presença de 27 UFs não comprova que todos os municípios estão presentes. Novembro de 2020 é o início de operação do Pix; uma competência não sustenta conclusões de crescimento ou sazonalidade.

## Reproduza a análise

Requisitos: Python 3.11 ou superior. Comandos abaixo para Linux/macOS:

```bash
git clone https://github.com/olvvgui/AnaliseDadosPix.git
cd AnaliseDadosPix
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Sem rede: executa todos os temas no snapshot versionado.
python -m src.main --local

# Reconstrói o dashboard e o CSV de indicadores.
python -m src.reporting.build

# Testes de ingestão, análise e geração do relatório.
python -m unittest discover -s tests -v
```

No Windows, ative o ambiente com `.venv\Scripts\Activate.ps1` no PowerShell. Os demais comandos são os mesmos.

As tabelas analíticas são gravadas em `data/processed/analises/<competencia>/<tema>/`. Os Parquets gerados e as coletas de trabalho ficam fora do Git; o snapshot comprimido e estável tem aproximadamente **320 KB** e permite reproduzir a demonstração offline.

## Colete outro período

```bash
# Coleta uma competência exata, sem limite explícito de registros.
python -m src.ingestion.ingest_pix \
  --data-base 202501 --competencia 202501 --sem-limite

# Substitua <coleta> pelo diretório informado pelo comando anterior.
python -m src.main --entrada data/pix_municipios/<coleta>/transacoes_pix.parquet
python -m src.reporting.build \
  --entrada data/pix_municipios/<coleta>/transacoes_pix.parquet \
  --saida docs/dashboard.html
```

Sem argumentos, a ingestão mantém os parâmetros originais: data inicial `202011`, limite de 500 e JSON. `DataBase` é uma data inicial; `--competencia` aplica um filtro de igualdade em `AnoMes`. Os recursos estão documentados como não pagináveis: **não é feita paginação com `$skip`**. Omitir `$top` não garante completude.

Cada coleta preserva a resposta original, o Parquet enriquecido e os metadados de origem. Para múltiplas competências, as análises são executadas separadamente por mês; o painel permite selecionar uma competência de cada vez.

## Decisões que importam

| Problema | Decisão |
|---|---|
| Contar as duas pontas do mesmo Pix | KPIs usam pagamentos; recebimentos aparecem separadamente. |
| Média de médias enviesada | Ticket agregado = soma dos valores ÷ soma das quantidades. |
| Confundir pessoas com população | `QT_PES` serve para pagamentos por pagador, não para indicadores por habitante. |
| Misturar períodos ou municípios homônimos | Competência explícita e chave `AnoMes + Municipio_Ibge`. |
| Perder registros sem localização | Preservação com indicador de qualidade e contagem nos metadados. |
| Classificar escala econômica como fraude | Outlier estatístico por UF/mês, com método e limites explícitos. |
| Demonstrar o projeto sem depender da API | Dashboard autocontido e snapshot real com proveniência. |

Os outliers usam Z robusto sobre `log1p`, com mediana e MAD, limiar absoluto de 3,5 e mínimo de oito municípios válidos no grupo. Grupos pequenos ou sem dispersão ficam **não avaliados**. A referência é calculada antes dos filtros geográficos, para não mudar a classificação quando se seleciona um município.

## Organização

```text
src/
  ingestion/       # Consulta, validação, enriquecimento e proveniência
  transform/       # Transformações geográficas e persistência
  analisys/        # Municípios, estados, regiões, tickets, KPIs e outliers
  reporting/       # Gerador Python + interface HTML/CSS/JavaScript
  main.py          # Execução por competência e tema
data/sample/      # Snapshot real comprimido e metadados
docs/             # Painel, captura, metodologia, resultados e dicionário
tests/            # Testes automatizados sem dependência de rede
.github/workflows/# CI em Python 3.11 e 3.12
```

O nome histórico `analisys` foi preservado para manter os imports existentes. O notebook em `notebook/exploration.ipynb` registra a exploração inicial; a demonstração reproduzível usa o pipeline em `src/`. O JSON legado em `data/raw/` não possui competência e não é usado pelo fluxo novo.

## Qualidade e limites

A CI executa testes, análises offline, construção do dashboard e navegação real em Chromium, disponibilizando o HTML como artefato. Os testes cobrem parâmetros da API, ausência de dados, duplicatas, localização desconhecida, denominadores nulos, ponderação, separação temporal, critérios de outliers e integridade do snapshot.

Não há base populacional nem auditoria externa de cobertura municipal. O cartograma representa UFs de forma esquemática, sem polígonos ou área territorial. O saldo é um fluxo de Pix observado, não a balança econômica completa de um município. Não há diagnóstico de fraude nem interpretação causal.

**Fonte:** [Estatísticas do Pix — Banco Central do Brasil](https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/documentacao). As estatísticas e definições pertencem à fonte indicada; este projeto é uma análise independente.

### Verificação opcional da interface

O painel não depende de Node para abrir. Para executar os testes de navegador
localmente, instale Node 22 e rode:

```bash
npm ci --prefix tests/browser
npx --prefix tests/browser playwright install chromium
node tests/browser/check.cjs
```

Os testes verificam filtros, paginação, exportação, estado vazio e layout móvel.
Para atualizar as capturas do README, use `UPDATE_SCREENSHOTS=1 node tests/browser/check.cjs`.
