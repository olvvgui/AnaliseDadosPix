import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from analisys import ANALISES, ticket_medio_base, total_pago_UF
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

    def test_catalogo_retorna_tabelas_sem_alterar_entrada(self):
        original = self.df.copy(deep=True)
        for funcoes in ANALISES.values():
            for funcao in funcoes:
                with self.subTest(analise=funcao.__name__):
                    self.assertIsInstance(funcao(self.df), pd.DataFrame)
                    pd.testing.assert_frame_equal(self.df, original)


if __name__ == "__main__":
    unittest.main()
