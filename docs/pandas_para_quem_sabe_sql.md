# Pandas para quem pensa em SQL

Esta é uma cola prática para analisar dados tabulares com Pandas. A ideia é
traduzir operações SQL para um `DataFrame` (`df`). Em Pandas, o resultado de
quase toda operação também é um `DataFrame` (ou uma `Series`, quando há apenas
uma coluna).

```python
import pandas as pd

df = pd.read_parquet("data/processed/transacoes_pix.parquet")
```

## Mapa rápido: SQL → Pandas

| SQL | Pandas |
|---|---|
| `SELECT * FROM tabela` | `df` |
| `SELECT a, b FROM tabela` | `df[["a", "b"]]` |
| `WHERE estado = 'SP'` | `df[df["estado"] == "SP"]` |
| `WHERE valor > 0 AND qtd > 10` | `df[(df["valor"] > 0) & (df["qtd"] > 10)]` |
| `ORDER BY valor DESC` | `df.sort_values("valor", ascending=False)` |
| `LIMIT 10` | `df.head(10)` |
| `DISTINCT estado` | `df["estado"].drop_duplicates()` |
| `GROUP BY` | `df.groupby(...)` |
| `JOIN` | `df.merge(...)` |
| `UNION ALL` | `pd.concat([...])` |
| `CASE WHEN` | `np.where(...)` ou `np.select(...)` |
| `IS NULL` | `df["coluna"].isna()` |

> Para combinar condições, use `&` (E), `|` (OU) e `~` (NÃO), sempre entre
> parênteses. Não use `and` ou `or` para comparar colunas.

## Inspecionar antes de analisar

```python
df.head()             # primeiros 5 registros
df.sample(5)          # amostra aleatória
df.shape              # (linhas, colunas)
df.columns            # nomes das colunas
df.info()             # tipos e valores não nulos
df.describe()         # resumo das colunas numéricas
df.isna().sum()       # quantidade de nulos por coluna
df.dtypes             # tipos de cada coluna
```

Equivalente aproximado a checar o schema e fazer um `SELECT * ... LIMIT 5`.

## SELECT: escolher e renomear colunas

```sql
SELECT Municipio, Estado, VL_PagadorPF
FROM pix;
```

```python
recorte = df[["Municipio", "Estado", "VL_PagadorPF"]]

# SELECT Municipio AS municipio, Estado AS uf FROM pix
recorte = df[["Municipio", "Estado"]].rename(
    columns={"Municipio": "municipio", "Estado": "uf"}
)
```

Uma coluna isolada produz uma `Series`; lista de uma coluna mantém um
`DataFrame`:

```python
df["Estado"]      # Series
df[["Estado"]]    # DataFrame
```

## WHERE: filtrar linhas

```sql
SELECT * FROM pix
WHERE Estado = 'SP'
  AND VL_PagadorPF > 1000000;
```

```python
filtro = df[
    (df["Estado"] == "SP")
    & (df["VL_PagadorPF"] > 1_000_000)
]
```

Outros filtros frequentes:

```python
df[df["Estado"].isin(["SP", "RJ", "MG"])]       # IN (...)
df[df["Municipio"].str.contains("Paulo", na=False)] # LIKE '%Paulo%'
df[df["VL_PagadorPF"].between(100, 1_000)]         # BETWEEN 100 AND 1000
df[df["Estado"].notna()]                            # IS NOT NULL
df[df["Estado"].isna()]                             # IS NULL
```

Também é possível usar uma sintaxe parecida com SQL:

```python
df.query("Estado == 'SP' and VL_PagadorPF > 1000000")
```

## ORDER BY, LIMIT e DISTINCT

```python
# ORDER BY VL_PagadorPF DESC, Municipio ASC
ranking = df.sort_values(
    ["VL_PagadorPF", "Municipio"], ascending=[False, True]
)

# LIMIT 10
top_10 = ranking.head(10)

# SELECT DISTINCT Estado FROM pix ORDER BY Estado
ufs = df["Estado"].drop_duplicates().sort_values()

# SELECT COUNT(DISTINCT Municipio) FROM pix
quantidade = df["Municipio"].nunique()
```

## Criar colunas: expressões e CASE WHEN

```sql
SELECT *,
       VL_PagadorPF + VL_PagadorPJ AS valor_total,
       CASE WHEN VL_PagadorPF >= 1000000 THEN 'alto' ELSE 'baixo' END AS faixa
FROM pix;
```

```python
import numpy as np

df = df.assign(
    valor_total=df["VL_PagadorPF"] + df["VL_PagadorPJ"],
    faixa=np.where(df["VL_PagadorPF"] >= 1_000_000, "alto", "baixo"),
)
```

Para várias condições, use `np.select`:

```python
df["porte"] = np.select(
    [df["valor_total"] >= 10_000_000, df["valor_total"] >= 1_000_000],
    ["grande", "médio"],
    default="pequeno",
)
```

## GROUP BY: métricas e agregações

```sql
SELECT Estado,
       SUM(VL_PagadorPF) AS valor_pf,
       AVG(QT_PagadorPF) AS media_qt,
       COUNT(*) AS municipios
FROM pix
GROUP BY Estado
ORDER BY valor_pf DESC;
```

```python
por_estado = (
    df.groupby("Estado", as_index=False)
      .agg(
          valor_pf=("VL_PagadorPF", "sum"),
          media_qt=("QT_PagadorPF", "mean"),
          municipios=("Municipio", "size"),
      )
      .sort_values("valor_pf", ascending=False)
)
```

Agregações comuns: `sum`, `mean`, `median`, `min`, `max`, `count`, `size`,
`nunique`, `std`.

Diferença importante: `count` não contabiliza nulos na coluna escolhida;
`size` conta as linhas do grupo, como `COUNT(*)`.

### HAVING

```sql
SELECT Estado, SUM(VL_PagadorPF) AS valor
FROM pix
GROUP BY Estado
HAVING SUM(VL_PagadorPF) > 10000000;
```

```python
por_estado = (
    df.groupby("Estado", as_index=False)
      .agg(valor=("VL_PagadorPF", "sum"))
      .query("valor > 10000000")
)
```

## JOIN: combinar DataFrames

```sql
SELECT p.*, r.nome_regiao
FROM pix p
LEFT JOIN regioes r ON p.Sigla_Regiao = r.sigla;
```

```python
resultado = df.merge(
    regioes,
    how="left",                         # inner, left, right ou outer
    left_on="Sigla_Regiao",
    right_on="sigla",
    validate="many_to_one",             # opcional: protege contra duplicações inesperadas
)
```

Quando a chave tem o mesmo nome nos dois DataFrames:

```python
resultado = df.merge(regioes, on="Sigla_Regiao", how="left")
```

## UNION ALL e UNION

```python
# UNION ALL
tudo = pd.concat([janeiro, fevereiro], ignore_index=True)

# UNION (remove linhas totalmente duplicadas)
sem_duplicatas = pd.concat([janeiro, fevereiro], ignore_index=True).drop_duplicates()
```

## NULL: encontrar, preencher e remover

```python
df["Estado"].isna()                       # equivalente a Estado IS NULL
df.dropna(subset=["Estado"])              # remove linhas cujo Estado é nulo
df["VL_PagadorPF"] = df["VL_PagadorPF"].fillna(0)  # COALESCE(coluna, 0)

# COALESCE(a, b, 'não informado')
df["nome"] = df["nome_a"].fillna(df["nome_b"]).fillna("não informado")
```

## Datas

```python
df["data"] = pd.to_datetime(df["data"], errors="coerce")

df["ano"] = df["data"].dt.year
df["mes"] = df["data"].dt.month
df["ano_mes"] = df["data"].dt.to_period("M")

# WHERE data >= '2025-01-01'
df_2025 = df[df["data"] >= "2025-01-01"]
```

Para agrupar por mês (parecido com `DATE_TRUNC('month', data)`):

```python
mensal = (
    df.groupby(df["data"].dt.to_period("M"), as_index=False)
      .agg(valor_total=("valor_total", "sum"))
)
```

## Funções de janela: uma versão útil

`transform` devolve um resultado com o mesmo número de linhas do DataFrame;
serve para cálculos do tipo `OVER (PARTITION BY ...)`.

```python
# SUM(valor_total) OVER (PARTITION BY Estado)
df["total_estado"] = df.groupby("Estado")["valor_total"].transform("sum")

# valor_total / SUM(valor_total) OVER (PARTITION BY Estado)
df["participacao_estado"] = df["valor_total"] / df["total_estado"]

# ROW_NUMBER() OVER (PARTITION BY Estado ORDER BY valor_total DESC)
df["rank_no_estado"] = (
    df.groupby("Estado")["valor_total"].rank(method="first", ascending=False)
)
```

## Ler e salvar arquivos

```python
# JSON retornado pela API do Pix: os registros estão na chave "value"
import json
from pathlib import Path

dados = json.loads(Path("data/raw/transacoes_pix.json").read_text(encoding="utf-8"))
df = pd.json_normalize(dados["value"])

# CSV e Parquet
df = pd.read_csv("arquivo.csv")
df = pd.read_parquet("data/processed/transacoes_pix.parquet")
df.to_parquet("data/processed/transacoes_pix.parquet", index=False)
df.to_csv("data/processed/transacoes_pix.csv", index=False)
```

## Receita recomendada para uma análise

```python
resultado = (
    df
    .assign(
        valor_total=lambda x: x["VL_PagadorPF"] + x["VL_PagadorPJ"],
    )
    .query("valor_total > 0")
    .groupby("Estado", as_index=False)
    .agg(valor_total=("valor_total", "sum"))
    .sort_values("valor_total", ascending=False)
)
```

Pense nessa sequência como uma consulta SQL legível, construída por etapas:
`SELECT`/expressões → `WHERE` → `GROUP BY` → `ORDER BY`.

## Armadilhas comuns

- `df["coluna"] == valor` cria uma série de `True`/`False`; use-a dentro de
  `df[...]` para filtrar.
- `df.sort_values(...)` não altera o DataFrame original, a menos que você
  atribua o resultado (`df = ...`) ou use `inplace=True`.
- Evite `for` para transformar cada linha. Prefira operações vetorizadas,
  como `+`, `fillna`, `where`, `map` e `groupby`.
- Após filtros, prefira `.copy()` se for alterar o resultado:
  `sp = df[df["Estado"] == "SP"].copy()`.
- Confirme os tipos antes de calcular: valores lidos como texto exigem
  conversão, por exemplo `pd.to_numeric(df["valor"], errors="coerce")`.
