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
