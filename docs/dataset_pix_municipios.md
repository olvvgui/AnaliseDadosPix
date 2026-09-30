# Dataset de transações Pix por município

## Fonte e escopo

Fonte: Banco Central do Brasil, serviço público `Pix_DadosAbertos`, versão `v1`,
recurso `TransacoesPixPorMunicipio(DataBase=@DataBase)`.

- [Documentação oficial](https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/documentacao)
- [Swagger oficial](https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/swagger-ui3)
- Especificações consultadas: `docs/bcb/especificacao.json` e `docs/bcb/swagger.json`.

Cada linha representa um município em uma competência mensal ou um registro
com localização não informada. Para municípios identificados, a chave de
validação é `(AnoMes, Municipio_Ibge)`. Os dados são agregados, separados entre
pessoas físicas (PF) e jurídicas (PJ), nas perspectivas do pagador e recebedor.

## Execução

Na raiz do projeto, com `pandas`, `pyarrow` e `requests` instalados:

```bash
# Mantém data inicial 202011, limite de 500 e resposta JSON.
.venv/bin/python -m src.ingestion.ingest_pix

# Solicita uma única competência e omite o limite explícito.
.venv/bin/python -m src.ingestion.ingest_pix \
  --data-base 202011 --competencia 202011 --sem-limite

# Personaliza a consulta e o diretório de saída.
.venv/bin/python -m src.ingestion.ingest_pix \
  --data-base 202501 --competencia 202501 --limite 1000 \
  --destino data/pix_municipios
```

O script reutiliza `src/ingestion/get_data.py`, também usado pelo fluxo antigo
`src/main.py`. A função `get_data()` preserva sua interface sem argumentos,
agora incluindo `AnoMes`, `Regiao` e ordenação determinística na consulta.
O novo comando apenas ingere dados; não executa as análises existentes.

## Parâmetros enviados

| Parâmetro | Padrão / comportamento |
|---|---|
| `@DataBase` | `'202011'`, configurável por `--data-base`. A documentação descreve uma data inicial. |
| `$top` | `500`; configurável por `--limite`. `--sem-limite` omite esse parâmetro. |
| `$format` | `json`. |
| `$select` | Todos os 17 campos anteriores, mais `AnoMes` e `Regiao`. |
| `$orderby` | `AnoMes asc,Municipio_Ibge asc`, para ordenação por competência e município. |
| `$filter` | Ausente por padrão; `--competencia AAAAMM` envia `AnoMes eq AAAAMM`. |

A ordenação explícita pode mudar quais registros aparecem nos primeiros 500,
comparada à coleta antiga sem ordenação. A data-base inicial não deve ser
interpretada como filtro de igualdade. O filtro de competência é validado
novamente na resposta. Datas inválidas, limites não positivos e competências
anteriores à data-base são rejeitados.

Não é utilizado `$skip`: o recurso está marcado como não paginável na
especificação. Omitir `$top` não comprova cobertura nacional ou ausência de
limites internos. Esta implementação faz uma única requisição, com timeout
de conexão de 10 segundos e leitura de 120 segundos, sem tentativas automáticas.

## Arquivos gerados

Cada execução cria `data/pix_municipios/<instante UTC>/`, sem sobrescrever coletas:

- `resposta.json`: conteúdo JSON retornado pela API, reformatado, preservando os campos de contexto.
- `transacoes_pix.parquet`: dataset validado e enriquecido.
- `metadados.json`: URL da fonte, parâmetros exatos, instante UTC, número de linhas,
  competências encontradas, municípios distintos (excluindo códigos ausentes),
  registros sem localização, tipos das colunas, indicação de
  limite atingido e `cobertura_nacional_validada: false`.

O JSON não recebe as colunas derivadas; elas são acrescentadas ao Parquet.
O dataset antigo em `data/raw/transacoes_pix.json` não é sobrescrito por este comando.

## Dicionário de dados

### Identificação e tempo

| Coluna | Tipo lógico | Origem e significado |
|---|---|---|
| `AnoMes` | Inteiro | **Nova na seleção**. Competência retornada pela API, no formato AAAAMM. |
| `Municipio_Ibge` | Inteiro anulável | Código IBGE do município; identificador, não medida. |
| `Municipio` | Texto | Nome do município. |
| `Estado_Ibge` | Inteiro anulável | Código IBGE do estado. |
| `Estado` | Texto | Nome do estado. |
| `Sigla_Regiao` | Texto | Sigla da região retornada pela API. |
| `Regiao` | Texto | **Nova na seleção**. Nome da região retornado pela API. |
| `UF` | Texto | Derivada de `Estado`, usando o mapeamento já existente no projeto. |
| `DataCompetencia` | Timestamp sem fuso | Primeiro dia do mês de `AnoMes`; facilita séries temporais. Não é a data de uma transação. |
| `Ano` | Inteiro | Ano extraído da competência. |
| `Mes` | Inteiro | Mês da competência, de 1 a 12. |
| `ColetadoEmUTC` | Timestamp UTC | Instante da coleta, igual para todos os registros da execução. |
| `LocalizacaoIdentificada` | Booleano | Indica presença dos códigos de município e estado e correspondência de UF. Permite separar registros sem localização. |

### Medidas originais preservadas

| Colunas | Tipo lógico | Significado |
|---|---|---|
| `VL_PagadorPF`, `VL_PagadorPJ` | Numérico | Valores pagos, em reais, por PF e PJ. |
| `VL_RecebedorPF`, `VL_RecebedorPJ` | Numérico | Valores recebidos, em reais, por PF e PJ. |
| `QT_PagadorPF`, `QT_PagadorPJ` | Inteiro anulável | Quantidades de transações pagas por PF e PJ. |
| `QT_RecebedorPF`, `QT_RecebedorPJ` | Inteiro anulável | Quantidades de transações recebidas por PF e PJ. |
| `QT_PES_PagadorPF`, `QT_PES_PagadorPJ` | Inteiro anulável | Quantidades de pagadores PF e PJ. |
| `QT_PES_RecebedorPF`, `QT_PES_RecebedorPJ` | Inteiro anulável | Quantidades de recebedores PF e PJ. |

São 19 colunas selecionadas na API e 6 derivadas, totalizando 25 no Parquet.
Valores monetários são convertidos para tipos numéricos do pandas, sem conversão
de moeda ou arredondamento explícito. Não há garantia de aritmética decimal exata.

## Validações e uso analítico

A ingestão rejeita respostas vazias ou malformadas, campos solicitados ausentes,
competências nulas ou inválidas, duplicatas município/mês com código municipal
preenchido, medidas negativas e contagens fracionárias. Registros sem código
municipal ou estadual são preservados; estados sem correspondência mantêm UF
ausente e `LocalizacaoIdentificada=false`. Não é atribuída uma identidade
municipal artificial às linhas sem código. Valores ausentes
nas medidas permanecem ausentes; não são substituídos por zero. Falhas HTTP ou
de validação encerram o comando com código diferente de zero.

Quando o número de linhas atinge o limite solicitado, o script informa possível
truncamento. Um resultado menor que o limite também não comprova completude.

Para analisar:

- Separe as competências antes de usar as funções atuais de `src/analisys`, que pressupõem um único mês.
- Para rankings geográficos, filtre `LocalizacaoIdentificada=true`. Registros sem localização continuam disponíveis para auditoria.
- Agrupe por código IBGE e competência; nomes de municípios podem se repetir.
- Calcule ticket dividindo valor por quantidade de transações do mesmo papel e tipo de pessoa.
- Calcule frequência dividindo pagamentos por pagadores; `QT_PES` não é população.
- Não some pagadores/recebedores entre meses como se fossem pessoas distintas no período inteiro.
- Não some pagamentos e recebimentos como quantidade de Pix distintos.
- Saldo recebido menos pago descreve o fluxo Pix observado, não toda a economia municipal.

A seleção antiga não continha `AnoMes`; não é seguro recuperá-lo apenas do
parâmetro inicial utilizado. Recolha os dados quando precisar da competência.

## Particularidades verificadas no servidor

A consulta real com cinco registros de 202011 retornou uma linha `N/D`, com
`Estado=NAO INFORMADO` e códigos geográficos nulos. Essa linha é preservada.
A região Norte veio com `Sigla_Regiao=NO` e `Regiao=NORTE`; os valores da API
são mantidos, sem reconstruir `Regiao` a partir de um mapa local.

O servidor rejeitou a ordenação quando espaços foram codificados como `+`.
O cliente usa `urlencode(..., quote_via=quote)` para enviar `%20` tanto na
ordenação quanto nos filtros.

## Integração com a apresentação do projeto

O snapshot de demonstração está em `data/sample/pix_202011.json.gz`, com seus
metadados e checksum. Ele foi coletado sem `$top` e filtrado por `AnoMes=202011`.
O comando `python -m src.main --local` usa esse snapshot e salva resultados por
competência. O JSON legado de `data/raw/`, sem `AnoMes`, não é mais a entrada
padrão do fluxo local. Arquivos sem competência são rejeitados pelo fluxo novo.

`python -m src.reporting.build` gera o dashboard offline; `--entrada` aceita
JSON, JSON.gz ou Parquet. Metadados são lidos de `metadados.json` ao lado da
entrada. Quando esse arquivo não existe, a proveniência é apresentada como
não informada e a cobertura continua não certificada.
