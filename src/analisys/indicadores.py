"""Indicadores agregados sem dupla contagem de pagamentos e recebimentos."""

import pandas as pd


def indicadores_base(df: pd.DataFrame) -> pd.DataFrame:
    """Calcula por competência quando disponível; não certifica cobertura nacional."""
    grupos = df.groupby("AnoMes", dropna=False) if "AnoMes" in df else [(None, df)]
    linhas = []
    for competencia, grupo in grupos:
        pago_pf = grupo["VL_PagadorPF"].sum(min_count=1)
        pago_pj = grupo["VL_PagadorPJ"].sum(min_count=1)
        pago = pago_pf + pago_pj
        quantidade_pf = grupo["QT_PagadorPF"].sum(min_count=1)
        quantidade_pj = grupo["QT_PagadorPJ"].sum(min_count=1)
        quantidade = quantidade_pf + quantidade_pj
        recebido = (grupo["VL_RecebedorPF"] + grupo["VL_RecebedorPJ"]).sum(min_count=1)
        linha = {
            "ValorPago": pago, "ValorRecebido": recebido, "QuantidadePagamentos": quantidade,
            "TicketMedio": pago / quantidade if pd.notna(quantidade) and quantidade > 0 else float("nan"),
            "ParticipacaoValorPF": pago_pf / pago if pd.notna(pago) and pago > 0 else float("nan"),
            "ParticipacaoValorPJ": pago_pj / pago if pd.notna(pago) and pago > 0 else float("nan"),
            "ParticipacaoQuantidadePF": quantidade_pf / quantidade if pd.notna(quantidade) and quantidade > 0 else float("nan"),
            "ParticipacaoQuantidadePJ": quantidade_pj / quantidade if pd.notna(quantidade) and quantidade > 0 else float("nan"),
            "Saldo": recebido - pago,
            "Registros": len(grupo),
            "UFs": grupo["UF"].nunique(),
        }
        if competencia is not None:
            linha["AnoMes"] = competencia
        linhas.append(linha)
    return pd.DataFrame(linhas)
