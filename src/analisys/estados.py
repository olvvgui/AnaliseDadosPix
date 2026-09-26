"""Rankings estaduais: agrega municípios antes de ordenar os resultados."""

import pandas as pd


def _ranking(df, prefixo, papel, coluna):
    return (
        df.assign(**{coluna: df[f"{prefixo}_{papel}PF"] + df[f"{prefixo}_{papel}PJ"]})
        .groupby(["Estado", "UF"], as_index=False, dropna=False)[coluna]
        .sum(min_count=1)
        .sort_values(coluna, ascending=False)
        .reset_index(drop=True)
    )


def total_pago_UF(df: pd.DataFrame) -> pd.DataFrame:
    return _ranking(df, "VL", "Pagador", "VL_totalPagoPorUF")


def total_recebido_UF(df: pd.DataFrame) -> pd.DataFrame:
    return _ranking(df, "VL", "Recebedor", "VL_totalRecebidoPorUF")


def total_transacao_recebedor_UF(df: pd.DataFrame) -> pd.DataFrame:
    return _ranking(df, "QT", "Recebedor", "QT_totalTransacaoPorUF")


def total_transacao_pagador_UF(df: pd.DataFrame) -> pd.DataFrame:
    return _ranking(df, "QT", "Pagador", "QT_totalTransacaoPorUF")
