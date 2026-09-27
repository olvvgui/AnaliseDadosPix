"""Participações de PF e PJ nas transações por região.

Pagamento e recebimento são somados: não representam Pix distintos.
"""

import pandas as pd

from .municipios import uso_total_pf_por_municipio, uso_total_pj_por_municipio

def uso_total_pf_por_regiao(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        uso_total_pf_por_municipio(df).groupby("Sigla_Regiao", as_index=False)
        .agg(UsoTotalPF=("UsoTotalPF", "sum"))
        .sort_values("UsoTotalPF", ascending=False)
        .reset_index(drop=True)
    )
    return resultado


def uso_total_pj_por_regiao(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        uso_total_pj_por_municipio(df).groupby("Sigla_Regiao", as_index=False)
        .agg(UsoTotalPJ=("UsoTotalPJ", "sum"))
        .sort_values("UsoTotalPJ", ascending=False)
        .reset_index(drop=True)
    )
    return resultado
