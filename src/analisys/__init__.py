"""Catálogo explícito de análises; cada função recebe e retorna um DataFrame."""

from .estados import (
    total_pago_UF,
    total_recebido_UF,
    total_transacao_pagador_UF,
    total_transacao_recebedor_UF,
)
from .municipios import (
    saldo_por_municipio,
    uso_total_pf_por_municipio,
    uso_total_pj_por_municipio,
    valor_total_pagado_por_municipio,
    valor_total_recebido_por_municipio,
)
from .pagadores import total_pix_por_municipio_pessoa, frequencia_pagamentos_por_pagador
from .comparacoes import comparacao_pf_pj_por_municipio, comparacao_pf_pj_por_regiao
from .regioes import uso_total_pf_por_regiao, uso_total_pj_por_regiao
from .ticket import ticket_medio_base, ticket_medio_por_municipio

from .indicadores import indicadores_base
from .outliers import outliers_por_estado

ANALISES = {
    "municipios": (
        valor_total_pagado_por_municipio, valor_total_recebido_por_municipio,
        uso_total_pf_por_municipio, uso_total_pj_por_municipio,
        saldo_por_municipio, comparacao_pf_pj_por_municipio,
    ),
    "regioes": (uso_total_pf_por_regiao, uso_total_pj_por_regiao, comparacao_pf_pj_por_regiao),
    "estados": (
        total_pago_UF, total_recebido_UF,
        total_transacao_pagador_UF, total_transacao_recebedor_UF,
    ),
    "pagadores": (total_pix_por_municipio_pessoa, frequencia_pagamentos_por_pagador),
    "ticket": (ticket_medio_base, ticket_medio_por_municipio),
    "indicadores": (indicadores_base,),
    "outliers": (outliers_por_estado,),
}
