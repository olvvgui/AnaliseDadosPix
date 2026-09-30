"""Consulta de transações Pix municipais na API pública do Banco Central."""

import re
from urllib.parse import quote, urlencode

import requests

URL_PIX = (
    "https://olinda.bcb.gov.br/olinda/servico/Pix_DadosAbertos/versao/v1/odata/"
    "TransacoesPixPorMunicipio(DataBase=@DataBase)"
)
COLUNAS_PIX = [
    "AnoMes", "Municipio_Ibge", "Municipio", "Estado_Ibge", "Estado",
    "Sigla_Regiao", "Regiao",
    "VL_PagadorPF", "QT_PagadorPF", "VL_RecebedorPF", "QT_RecebedorPF",
    "QT_PES_PagadorPF", "QT_PES_RecebedorPF",
    "VL_PagadorPJ", "QT_PagadorPJ", "VL_RecebedorPJ", "QT_RecebedorPJ",
    "QT_PES_PagadorPJ", "QT_PES_RecebedorPJ",
]


def validar_competencia(valor: str) -> str:
    if not re.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])", valor) or valor[:4] == "0000":
        raise ValueError("A competência deve estar no formato AAAAMM, com mês válido.")
    return valor


def parametros_consulta(data_base="202011", limite=500, competencia=None):
    validar_competencia(data_base)
    if limite is not None and (isinstance(limite, bool) or not isinstance(limite, int) or limite <= 0):
        raise ValueError("O limite deve ser um inteiro positivo ou None.")
    parametros = {
        "@DataBase": f"'{data_base}'",
        "$format": "json",
        "$select": ",".join(COLUNAS_PIX),
        "$orderby": "AnoMes asc,Municipio_Ibge asc",
    }
    if limite is not None:
        parametros["$top"] = limite
    if competencia is not None:
        validar_competencia(competencia)
        if competencia < data_base:
            raise ValueError("A competência não pode ser anterior à data-base inicial.")
        parametros["$filter"] = f"AnoMes eq {competencia}"
    return parametros


def consultar_pix(data_base="202011", limite=500, competencia=None):
    parametros = parametros_consulta(data_base, limite, competencia)
    # O servidor Olinda interpreta '+' literalmente; espaços precisam ser %20.
    consulta = urlencode(parametros, quote_via=quote)
    resposta = requests.get(URL_PIX, params=consulta, timeout=(10, 120))
    resposta.raise_for_status()
    dados = resposta.json()
    if not isinstance(dados, dict) or not isinstance(dados.get("value"), list):
        raise ValueError("Resposta da API inválida: esperado um objeto com lista 'value'.")
    return dados


def get_data(data_base="202011", limite=500, competencia=None):
    """Interface compatível com main.py; preserva os padrões da coleta anterior."""
    try:
        return consultar_pix(data_base, limite, competencia)
    except (requests.RequestException, ValueError) as erro:
        print(f"Erro ao consumir a API: {erro}")
        return None
