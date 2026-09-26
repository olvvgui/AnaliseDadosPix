"""Ticket médio ponderado das transações pagas na base disponível."""

import pandas as pd


def ticket_medio_base(df: pd.DataFrame) -> pd.DataFrame:
    valores = df["VL_PagadorPF"] + df["VL_PagadorPJ"]
    quantidades = df["QT_PagadorPF"] + df["QT_PagadorPJ"]
    valor = valores.sum(min_count=1)
    quantidade = quantidades.sum(min_count=1)
    ticket = valor / quantidade if pd.notna(quantidade) and quantidade > 0 else float("nan")
    return pd.DataFrame({
        "VL_totalPago": [valor],
        "QT_totalTransacoesPagas": [quantidade],
        "TicketMedio": [ticket],
    })
