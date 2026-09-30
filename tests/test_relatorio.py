"""Testes das decisões analíticas e da geração offline, com dados conhecidos."""

import json
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.analisys.indicadores import indicadores_base
from src.analisys.outliers import outliers_por_estado
from src.ingestion.get_data import COLUNAS_PIX
from src.main import executar
from src.reporting.build import DEFAULT_INPUT, carregar, gerar, preparar_relatorio
from src.transform.etl import add_regiao


def dados():
    rows = []
    for mes in (202011, 202012):
        for i in range(10):
            r = {c: 1 for c in COLUNAS_PIX}
            r.update(AnoMes=mes, Municipio_Ibge=100+i, Municipio=f"Município {i}",
                     Estado_Ibge=35, Estado="São Paulo", UF="SP", Sigla_Regiao="SE", Regiao="SUDESTE",
                     VL_PagadorPF=float(100+i*10) if i<9 else 10000000., VL_PagadorPJ=0.,
                     QT_PagadorPF=10, QT_PagadorPJ=0, LocalizacaoIdentificada=True)
            rows.append(r)
    return pd.DataFrame(rows)


class RelatorioTest(unittest.TestCase):
    def test_outlier_com_referencia_estadual_por_mes(self):
        resultado = outliers_por_estado(dados())
        self.assertEqual(resultado.Outlier.sum(), 2)
        self.assertEqual(set(resultado.loc[resultado.Outlier, 'Municipio_Ibge']), {109})
        self.assertEqual(resultado.groupby('AnoMes').Outlier.sum().tolist(), [1, 1])

    def test_grupo_pequeno_mad_zero_e_uf_ausente_nao_sao_avaliados(self):
        for df in (dados().head(3), dados().assign(VL_PagadorPF=100.), dados().assign(UF=None)):
            result = outliers_por_estado(df)
            self.assertFalse(result.Outlier.any())
            self.assertFalse(result.Avaliado_ValorPago.any())

    def test_indicadores_nao_somam_duas_pontas_nem_misturam_meses(self):
        df = dados().head(2).copy()
        df.loc[0, ['VL_PagadorPF', 'QT_PagadorPF']] = [100., 1]
        df.loc[1, ['VL_PagadorPF', 'QT_PagadorPF']] = [900., 3]
        kpi = indicadores_base(df).iloc[0]
        self.assertEqual(kpi.ValorPago, 1000.)
        self.assertEqual(kpi.QuantidadePagamentos, 4)
        self.assertEqual(kpi.TicketMedio, 250.)
        self.assertEqual(len(indicadores_base(dados())), 2)
        sem_pagamentos = indicadores_base(df.assign(QT_PagadorPF=0))
        self.assertTrue(sem_pagamentos.TicketMedio.isna().all())

    def test_regiao_preserva_fonte_e_suporta_sigla_no(self):
        df = pd.DataFrame({'Sigla_Regiao':['NO', 'NO'], 'Regiao':['NORTE', None]})
        self.assertEqual(add_regiao(df).Regiao.tolist(), ['NORTE', 'NORTE'])
        self.assertTrue(pd.isna(df.loc[1, 'Regiao']))

    def test_snapshot_real_tem_chave_unica_e_competencia(self):
        df = carregar(DEFAULT_INPUT)
        self.assertEqual(set(df.AnoMes), {202011})
        self.assertEqual(df.UF.nunique(), 27)
        self.assertFalse(df[df.Municipio_Ibge.notna()].duplicated(['AnoMes','Municipio_Ibge']).any())
        self.assertEqual(df.shape[0], 5569)
        self.assertEqual((~df.LocalizacaoIdentificada).sum(), 1)

    def test_dashboard_escapa_dados_e_inclui_outliers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            df = dados()
            df.loc[0, 'Municipio'] = '</script><script>alert(1)</script>'
            (path/'input.json').write_text(json.dumps({'value': df.to_dict('records')}))
            output = gerar(path/'input.json', path/'dashboard.html')
            html = output.read_text()
            self.assertNotIn('</script><script>alert(1)', html)
            self.assertIn('\\u003c/script>', html)
            self.assertNotIn('__PIX_PAYLOAD__', html)
            self.assertTrue(output.with_suffix('.csv').exists())

    def test_pipeline_separa_competencias_e_nao_altera_entrada(self):
        df = dados()
        original = df.copy(deep=True)
        preparar_relatorio(df)
        pd.testing.assert_frame_equal(df, original)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)
            entrada = path/'input.json'
            entrada.write_text(json.dumps({'value': df.to_dict('records')}))
            executar(entrada, path/'saida', tema='indicadores')
            for mes in (202011, 202012):
                arquivo = path/'saida'/str(mes)/'indicadores/indicadores_base.parquet'
                self.assertEqual(pd.read_parquet(arquivo).iloc[0].AnoMes, mes)

    def test_medida_sem_dispersao_nao_produz_infinito(self):
        result = outliers_por_estado(dados().assign(QT_PagadorPF=0))
        self.assertFalse(result.Avaliado_TicketMedio.any())
        self.assertFalse(np.isinf(result.Score_TicketMedio.dropna()).any())


if __name__ == '__main__':
    unittest.main()
