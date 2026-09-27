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


def ticket_medio_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    """Tickets municipais ponderados por papel e tipo de pessoa."""
    from .comparacoes import comparacao_pf_pj_por_municipio
    from .municipios import COLUNAS_LOCALIZACAO

    resultado = comparacao_pf_pj_por_municipio(df)
    colunas = [f"TicketMedio_{papel}{pessoa}" for papel in ("Pagador", "Recebedor")
               for pessoa in ("PF", "PJ", "Total")]
    return (
        resultado[COLUNAS_LOCALIZACAO + colunas]
        .sort_values("TicketMedio_PagadorTotal", ascending=False)
        .reset_index(drop=True)
    )
