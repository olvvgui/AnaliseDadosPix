"""Valores e participações em transações por município."""

import pandas as pd

COLUNAS_LOCALIZACAO = ["Municipio", "UF", "Sigla_Regiao"]

def valor_total_pagado_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        df.assign(
            VL_totalPagadoMun=lambda x: x["VL_PagadorPF"] + x["VL_PagadorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["VL_totalPagadoMun"]
        ].sort_values("VL_totalPagadoMun", ascending=False).reset_index(drop=True)
    )
    return resultado


def valor_total_recebido_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        df.assign(
            VL_totalRecebidoMun=lambda x: x["VL_RecebedorPF"] + x["VL_RecebedorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["VL_totalRecebidoMun"]
        ].sort_values("VL_totalRecebidoMun", ascending=False).reset_index(drop=True)
    )
    return resultado


def uso_total_pf_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        df.assign(
            UsoTotalPF=lambda x: x["QT_PagadorPF"] + x["QT_RecebedorPF"],
        )[
            COLUNAS_LOCALIZACAO + ["UsoTotalPF"]
        ].sort_values("UsoTotalPF", ascending=False).reset_index(drop=True)
    )
    return resultado


def uso_total_pj_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = (
        df.assign(
            UsoTotalPJ=lambda x: x["QT_PagadorPJ"] + x["QT_RecebedorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["UsoTotalPJ"]
        ].sort_values("UsoTotalPJ", ascending=False).reset_index(drop=True)
    )
    return resultado



def saldo_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    """Saldo das transações Pix da base: recebido menos pago."""
    return (
        df.assign(
            VL_TotalPago=df["VL_PagadorPF"] + df["VL_PagadorPJ"],
            VL_TotalRecebido=df["VL_RecebedorPF"] + df["VL_RecebedorPJ"],
        )
        .assign(Saldo=lambda x: x["VL_TotalRecebido"] - x["VL_TotalPago"])
        [COLUNAS_LOCALIZACAO + ["VL_TotalPago", "VL_TotalRecebido", "Saldo"]]
        .sort_values("Saldo", ascending=False)
        .reset_index(drop=True)
    )
