import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock
from urllib.parse import parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.ingestion.get_data import COLUNAS_PIX, consultar_pix, parametros_consulta
from src.ingestion.ingest_pix import ingerir, preparar_dataset


def registro():
    linha = {coluna: 10 for coluna in COLUNAS_PIX}
    linha.update(AnoMes=202011, Municipio_Ibge=3550308, Municipio="SAO PAULO",
                 Estado_Ibge=35, Estado="São Paulo", Sigla_Regiao="SE", Regiao="SUDESTE")
    return linha


class IngestaoTest(unittest.TestCase):
    def test_parametros_preservam_padrao_e_ampliam_colunas(self):
        params = parametros_consulta()
        self.assertEqual(params["@DataBase"], "'202011'")
        self.assertEqual(params["$top"], 500)
        self.assertIn("AnoMes", params["$select"].split(","))
        params = parametros_consulta(limite=None, competencia="202012")
        self.assertNotIn("$top", params)
        self.assertEqual(params["$filter"], "AnoMes eq 202012")
        self.assertNotIn("$skip", params)

    def test_rejeita_parametros_invalidos(self):
        for args in ({"data_base": "202013"}, {"limite": 0}, {"competencia": "202010"}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                parametros_consulta(**args)

    @patch("src.ingestion.get_data.requests.get")
    def test_consulta_envia_parametros_e_valida_resposta(self, get):
        get.return_value = Mock(json=lambda: {"value": [registro()]})
        self.assertEqual(len(consultar_pix()["value"]), 1)
        consulta = get.call_args.kwargs["params"]
        self.assertEqual(parse_qs(consulta)["$top"], ["500"])
        self.assertIn("%20", consulta)
        self.assertNotIn("+", consulta)
        get.return_value.raise_for_status.assert_called_once()
        get.return_value.json = lambda: {"erro": "falha"}
        with self.assertRaises(ValueError):
            consultar_pix()

    def test_competencia_tipos_e_nulos(self):
        linha = registro()
        linha["QT_PagadorPF"] = None
        df = preparar_dataset({"value": [linha]}, "2026-09-27T12:00:00+00:00")
        self.assertEqual(df.loc[0, "UF"], "SP")
        self.assertEqual(df.loc[0, "DataCompetencia"], pd.Timestamp("2020-11-01"))
        self.assertEqual((df.loc[0, "Ano"], df.loc[0, "Mes"]), (2020, 11))
        self.assertTrue(pd.isna(df.loc[0, "QT_PagadorPF"]))
        self.assertEqual(str(df.ColetadoEmUTC.dt.tz), "UTC")

    def test_rejeita_duplicatas_campos_ausentes_e_filtro_ignorado(self):
        for linhas, competencia in (([registro(), registro()], None),
                                     ([{"AnoMes": 202011}], None),
                                     ([registro()], "202012"), ([], None)):
            with self.subTest(linhas=linhas), self.assertRaises(ValueError):
                preparar_dataset({"value": linhas}, "2026-09-27T12:00:00+00:00", competencia)

    def test_preserva_localizacao_nao_informada(self):
        linha = registro()
        linha.update(Municipio_Ibge=None, Estado_Ibge=None, Estado="NAO INFORMADO",
                     Municipio="N/D", Sigla_Regiao=None, Regiao="Nao informado")
        df = preparar_dataset({"value": [linha]}, "2026-09-27T12:00:00+00:00")
        self.assertFalse(df.loc[0, "LocalizacaoIdentificada"])
        self.assertTrue(pd.isna(df.loc[0, "UF"]))
        self.assertEqual(df.loc[0, "VL_PagadorPF"], 10)

    def test_rejeita_competencia_curta_infinito_e_contagem_fracionaria(self):
        for coluna, valor in (("AnoMes", 20201), ("VL_PagadorPF", float("inf")), ("QT_PagadorPF", 1.5)):
            linha = registro()
            linha[coluna] = valor
            with self.subTest(coluna=coluna), self.assertRaises((ValueError, TypeError)):
                preparar_dataset({"value": [linha]}, "2026-09-27T12:00:00+00:00")

    @patch("src.ingestion.ingest_pix.consultar_pix", return_value={"value": [registro()]})
    def test_persiste_dataset_e_proveniencia_sem_sobrescrever(self, consulta):
        with tempfile.TemporaryDirectory() as destino:
            pasta = ingerir(limite=1, destino=destino)
            segunda = ingerir(limite=1, destino=destino)
            self.assertNotEqual(pasta, segunda)
            self.assertEqual(len(pd.read_parquet(pasta / "transacoes_pix.parquet")), 1)
            meta = json.loads((pasta / "metadados.json").read_text())
            self.assertTrue(meta["limite_atingido"])
            self.assertFalse(meta["cobertura_nacional_validada"])
            self.assertEqual(meta["competencias"], [202011])
            self.assertEqual(json.loads((pasta / "resposta.json").read_text())["value"][0], registro())


if __name__ == "__main__":
    unittest.main()
