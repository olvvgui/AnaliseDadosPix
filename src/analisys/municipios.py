"""Valores e participações em transações por município."""

import pandas as pd

from transform.etl import ordenar_por_municipio

COLUNAS_LOCALIZACAO = ["Municipio", "UF", "Sigla_Regiao"]

def valor_total_pagado_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = ordenar_por_municipio(
        df.assign(
            VL_totalPagadoMun=lambda x: x["VL_PagadorPF"] + x["VL_PagadorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["VL_totalPagadoMun"]
        ]
    )
    return resultado


def valor_total_recebido_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = ordenar_por_municipio(
        df.assign(
            VL_totalRecebidoMun=lambda x: x["VL_RecebedorPF"] + x["VL_RecebedorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["VL_totalRecebidoMun"]
        ]
    )
    return resultado


def uso_total_pf_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = ordenar_por_municipio(
        df.assign(
            UsoTotalPF=lambda x: x["QT_PagadorPF"] + x["QT_RecebedorPF"],
        )[
            COLUNAS_LOCALIZACAO + ["UsoTotalPF"]
        ]
    )
    return resultado


def uso_total_pj_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    resultado = ordenar_por_municipio(
        df.assign(
            UsoTotalPJ=lambda x: x["QT_PagadorPJ"] + x["QT_RecebedorPJ"],
        )[
            COLUNAS_LOCALIZACAO + ["UsoTotalPJ"]
        ]
    )
    return resultado


