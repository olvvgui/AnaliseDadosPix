import json
import unicodedata
from pathlib import Path

import pandas as pd


def read_json(caminho: Path) -> pd.DataFrame:
    with caminho.open(encoding="utf-8") as arq:
        res = json.load(arq)

    raw_df = pd.json_normalize(res["value"])
    return raw_df


def remover_acentos(texto):
    return unicodedata.normalize("NFKD", texto).encode("ASCII", "ignore").decode("utf-8")

def ordenar_por_municipio(df: pd.DataFrame) -> pd.DataFrame:
    return df.sort_values(
        by="Municipio",
        key=lambda coluna: coluna.map(remover_acentos),
    ).reset_index(drop=True)


def add_uf(raw_df: pd.DataFrame) -> pd.DataFrame:
    mapa_uf = {
        "ACRE": "AC", "ALAGOAS": "AL", "AMAPA": "AP", "AMAZONAS": "AM",
        "BAHIA": "BA", "CEARA": "CE", "DISTRITO FEDERAL": "DF",
        "ESPIRITO SANTO": "ES", "GOIAS": "GO", "MARANHAO": "MA",
        "MATO GROSSO": "MT", "MATO GROSSO DO SUL": "MS", "MINAS GERAIS": "MG",
        "PARA": "PA", "PARAIBA": "PB", "PARANA": "PR", "PERNAMBUCO": "PE",
        "PIAUI": "PI", "RIO DE JANEIRO": "RJ", "RIO GRANDE DO NORTE": "RN",
        "RIO GRANDE DO SUL": "RS", "RONDONIA": "RO", "RORAIMA": "RR",
        "SANTA CATARINA": "SC", "SAO PAULO": "SP", "SERGIPE": "SE", "TOCANTINS": "TO",
    }
    estados = raw_df["Estado"].map(
        lambda estado: remover_acentos(estado).strip().upper() if pd.notna(estado) else estado
    )
    return raw_df.assign(UF=estados.map(mapa_uf))


def add_regiao(raw_df: pd.DataFrame) -> pd.DataFrame:
    mapa_regiao = {
        "N": "NORTE",
        "NO": "NORTE",
        "NE": "NORDESTE",
        "CO": "CENTRO-OESTE",
        "SE": "SUDESTE",
        "SU": "SUL",
    }
    regioes = raw_df["Sigla_Regiao"].map(mapa_regiao)
    if "Regiao" in raw_df:
        regioes = raw_df["Regiao"].fillna(regioes)
    return raw_df.assign(Regiao=regioes)


def to_parquet(raw_df: pd.DataFrame, caminho: Path) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    raw_df.to_parquet(caminho, index=False)
