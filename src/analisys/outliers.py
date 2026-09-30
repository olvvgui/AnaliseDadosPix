"""Outliers municipais relativos ao estado e à competência, não indícios de fraude."""

import numpy as np
import pandas as pd


def outliers_por_estado(df: pd.DataFrame, minimo=8, limiar=3.5) -> pd.DataFrame:
    """Z robusto em log1p: 0.67449 * (x-mediana) / MAD; sem escala, não avalia."""
    if minimo < 3 or limiar <= 0:
        raise ValueError("Use pelo menos três observações e limiar positivo.")
    resultado = df[[c for c in ["AnoMes", "Municipio_Ibge", "Municipio", "UF", "Sigla_Regiao"] if c in df]].copy()
    resultado["ValorPago"] = df["VL_PagadorPF"] + df["VL_PagadorPJ"]
    quantidade = df["QT_PagadorPF"] + df["QT_PagadorPJ"]
    resultado["TicketMedio"] = resultado["ValorPago"] / quantidade.where(quantidade > 0)
    chaves = (["AnoMes"] if "AnoMes" in df else []) + ["UF"]
    for medida in ("ValorPago", "TicketMedio"):
        valores = np.log1p(resultado[medida].where(resultado[medida] >= 0))
        grupos = valores.groupby([resultado[c] for c in chaves], dropna=True)
        mediana = grupos.transform("median")
        mad = (valores - mediana).abs().groupby([resultado[c] for c in chaves], dropna=True).transform("median")
        valido = (grupos.transform("count") >= minimo) & (mad > 0) & valores.notna()
        score = (0.6744897501960817 * (valores - mediana) / mad.where(valido)).where(valido)
        resultado[f"Score_{medida}"] = score
        resultado[f"Avaliado_{medida}"] = valido
        resultado[f"Outlier_{medida}"] = score.abs() > limiar
    resultado["Outlier"] = resultado["Outlier_ValorPago"] | resultado["Outlier_TicketMedio"]
    return resultado.sort_values("ValorPago", ascending=False).reset_index(drop=True)
