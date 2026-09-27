"""Quantidade de pagadores PF + PJ; não equivale à população municipal."""

import pandas as pd

from .municipios import COLUNAS_LOCALIZACAO


def total_pix_por_municipio_pessoa(df: pd.DataFrame) -> pd.DataFrame:
    """Preserva o nome do notebook, mas mede pessoas/entidades, não Pix."""
    return (
        df.assign(QT_PES_Total=df["QT_PES_PagadorPF"] + df["QT_PES_PagadorPJ"])
        [COLUNAS_LOCALIZACAO + ["QT_PES_Total"]]
        .sort_values("QT_PES_Total", ascending=False)
        .reset_index(drop=True)
    )


def frequencia_pagamentos_por_pagador(df: pd.DataFrame) -> pd.DataFrame:
    """Pagamentos por pagador municipal no período, separados por PF/PJ."""
    from .comparacoes import dividir_seguro

    resultado = df[COLUNAS_LOCALIZACAO].copy()
    for pessoa in ("PF", "PJ"):
        resultado[f"QT_Pagador{pessoa}"] = df[f"QT_Pagador{pessoa}"]
        resultado[f"QT_PES_Pagador{pessoa}"] = df[f"QT_PES_Pagador{pessoa}"]
    resultado["QT_PagadorTotal"] = df["QT_PagadorPF"] + df["QT_PagadorPJ"]
    resultado["QT_PES_PagadorTotal"] = df["QT_PES_PagadorPF"] + df["QT_PES_PagadorPJ"]
    for pessoa in ("PF", "PJ", "Total"):
        resultado[f"PagamentosPorPagador{pessoa}"] = dividir_seguro(
            resultado[f"QT_Pagador{pessoa}"], resultado[f"QT_PES_Pagador{pessoa}"]
        )
    return resultado.sort_values("PagamentosPorPagadorTotal", ascending=False).reset_index(drop=True)
