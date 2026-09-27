"""Comparações PF/PJ: pagamentos e recebimentos permanecem separados."""

import pandas as pd

from .municipios import COLUNAS_LOCALIZACAO


def dividir_seguro(numerador: pd.Series, denominador: pd.Series) -> pd.Series:
    """Razões sem denominador positivo são ausentes, nunca infinitas."""
    return numerador / denominador.where(denominador > 0)


def indicadores_pf_pj(df: pd.DataFrame) -> pd.DataFrame:
    resultado = df.copy()
    for papel in ("Pagador", "Recebedor"):
        for medida in ("VL", "QT"):
            total = resultado[f"{medida}_{papel}PF"] + resultado[f"{medida}_{papel}PJ"]
            resultado[f"{medida}_{papel}Total"] = total
            for pessoa in ("PF", "PJ"):
                resultado[f"Participacao_{medida}_{papel}{pessoa}"] = dividir_seguro(
                    resultado[f"{medida}_{papel}{pessoa}"], total
                )
        for pessoa in ("PF", "PJ", "Total"):
            resultado[f"TicketMedio_{papel}{pessoa}"] = dividir_seguro(
                resultado[f"VL_{papel}{pessoa}"], resultado[f"QT_{papel}{pessoa}"]
            )
    return resultado.sort_values("VL_PagadorTotal", ascending=False).reset_index(drop=True)


def comparacao_pf_pj_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    colunas = [f"{medida}_{papel}{pessoa}" for papel in ("Pagador", "Recebedor")
               for medida in ("VL", "QT") for pessoa in ("PF", "PJ")]
    return indicadores_pf_pj(df[COLUNAS_LOCALIZACAO + colunas])


def comparacao_pf_pj_por_regiao(df: pd.DataFrame) -> pd.DataFrame:
    colunas = [f"{medida}_{papel}{pessoa}" for papel in ("Pagador", "Recebedor")
               for medida in ("VL", "QT") for pessoa in ("PF", "PJ")]
    totais = df.groupby("Sigla_Regiao", as_index=False, dropna=False)[colunas].sum(min_count=1)
    return indicadores_pf_pj(totais)
