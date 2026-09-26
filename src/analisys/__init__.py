"""Catálogo explícito de análises; cada função recebe e retorna um DataFrame."""

from .estados import (
    total_pago_UF,
    total_recebido_UF,
    total_transacao_pagador_UF,
    total_transacao_recebedor_UF,
)
from .municipios import (
    uso_total_pf_por_municipio,
    uso_total_pj_por_municipio,
    valor_total_pagado_por_municipio,
    valor_total_recebido_por_municipio,
)
from .pagadores import total_pix_por_municipio_pessoa
from .regioes import uso_total_pf_por_regiao, uso_total_pj_por_regiao
from .ticket import ticket_medio_base

ANALISES = {
    "municipios": (
        valor_total_pagado_por_municipio, valor_total_recebido_por_municipio,
        uso_total_pf_por_municipio, uso_total_pj_por_municipio,
    ),
    "regioes": (uso_total_pf_por_regiao, uso_total_pj_por_regiao),
    "estados": (
        total_pago_UF, total_recebido_UF,
        total_transacao_pagador_UF, total_transacao_recebedor_UF,
    ),
    "pagadores": (total_pix_por_municipio_pessoa,),
    "ticket": (ticket_medio_base,),
}
