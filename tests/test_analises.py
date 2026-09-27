import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from analisys import (
    ANALISES, ticket_medio_base, total_pago_UF, saldo_por_municipio,
    comparacao_pf_pj_por_municipio, comparacao_pf_pj_por_regiao,
    frequencia_pagamentos_por_pagador, ticket_medio_por_municipio,
)
from transform.etl import add_uf


class AnalisesTest(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            "Municipio": ["A", "B", "C"],
            "Estado": ["São Paulo", "São Paulo", "Distrito Federal"],
            "Sigla_Regiao": ["SE", "SE", "CO"],
            "VL_PagadorPF": [100., 200., 50.], "VL_PagadorPJ": [10., 20., 5.],
            "QT_PagadorPF": [1, 2, 1], "QT_PagadorPJ": [1, 1, 1],
            "VL_RecebedorPF": [50., 20., 30.], "VL_RecebedorPJ": [5., 2., 3.],
            "QT_RecebedorPF": [2, 2, 2], "QT_RecebedorPJ": [1, 1, 1],
            "QT_PES_PagadorPF": [1, 1, 1], "QT_PES_PagadorPJ": [1, 1, 1],
        })
        self.df = add_uf(self.df)

    def test_agrega_municipios_da_mesma_uf(self):
        resultado = total_pago_UF(self.df)
        self.assertEqual(resultado["UF"].tolist(), ["SP", "DF"])
        self.assertEqual(resultado["VL_totalPagoPorUF"].tolist(), [330., 55.])

    def test_ticket_ponderado_e_sem_transacoes(self):
        self.assertEqual(ticket_medio_base(self.df).loc[0, "TicketMedio"], 55.)
        vazio = self.df.assign(QT_PagadorPF=0, QT_PagadorPJ=0)
        self.assertTrue(pd.isna(ticket_medio_base(vazio).loc[0, "TicketMedio"]))

    def test_saldo_preserva_sinal_e_ordena(self):
        df = self.df.copy()
        df.loc[2, "VL_RecebedorPJ"] = 100.
        resultado = saldo_por_municipio(df)
        self.assertEqual(resultado["Municipio"].tolist(), ["C", "A", "B"])
        self.assertEqual(resultado["Saldo"].tolist(), [75., -55., -198.])

    def test_comparacao_regional_agrega_antes_de_calcular_ticket(self):
        resultado = comparacao_pf_pj_por_regiao(self.df)
        self.assertEqual(resultado["Sigla_Regiao"].tolist(), ["SE", "CO"])
        se = resultado.iloc[0]
        self.assertEqual(se["VL_PagadorTotal"], 330.)
        self.assertEqual(se["QT_PagadorTotal"], 5)
        self.assertEqual(se["TicketMedio_PagadorTotal"], 66.)
        self.assertAlmostEqual(se["Participacao_VL_PagadorPF"], 300 / 330)
        self.assertAlmostEqual(se["Participacao_QT_PagadorPJ"], 2 / 5)
        self.assertEqual(se["VL_RecebedorTotal"], 77.)

    def test_tickets_municipais_separam_pagamento_e_recebimento(self):
        resultado = ticket_medio_por_municipio(self.df)
        self.assertEqual(resultado["Municipio"].tolist(), ["B", "A", "C"])
        a = resultado.set_index("Municipio").loc["A"]
        self.assertEqual(a["TicketMedio_PagadorTotal"], 55.)
        self.assertAlmostEqual(a["TicketMedio_RecebedorTotal"], 55 / 3)
        self.assertEqual(a["TicketMedio_PagadorPF"], 100.)

    def test_frequencia_usa_pagadores_e_nao_populacao(self):
        df = self.df.copy()
        df.loc[0, "QT_PagadorPF"] = 10
        resultado = frequencia_pagamentos_por_pagador(df)
        self.assertEqual(resultado.iloc[0]["Municipio"], "A")
        self.assertEqual(resultado.iloc[0]["PagamentosPorPagadorPF"], 10.)
        self.assertEqual(resultado.iloc[0]["PagamentosPorPagadorTotal"], 5.5)

    def test_razoes_sem_denominador_sao_ausentes(self):
        df = self.df.assign(
            QT_PagadorPF=0, QT_PagadorPJ=0, VL_PagadorPF=0., VL_PagadorPJ=0.,
            QT_PES_PagadorPF=0, QT_PES_PagadorPJ=0,
        )
        comparacao = comparacao_pf_pj_por_municipio(df)
        for coluna in ("TicketMedio_PagadorTotal", "Participacao_VL_PagadorPF",
                       "Participacao_QT_PagadorPJ"):
            self.assertTrue(comparacao[coluna].isna().all())
        self.assertTrue(frequencia_pagamentos_por_pagador(df)["PagamentosPorPagadorTotal"].isna().all())
        df["QT_PES_PagadorPF"] = float("nan")
        self.assertTrue(frequencia_pagamentos_por_pagador(df)["PagamentosPorPagadorTotal"].isna().all())

    def test_catalogo_retorna_tabelas_sem_alterar_entrada(self):
        original = self.df.copy(deep=True)
        for funcoes in ANALISES.values():
            for funcao in funcoes:
                with self.subTest(analise=funcao.__name__):
                    self.assertIsInstance(funcao(self.df), pd.DataFrame)
                    pd.testing.assert_frame_equal(self.df, original)


if __name__ == "__main__":
    unittest.main()
