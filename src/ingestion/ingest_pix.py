"""Execute da raiz: python -m src.ingestion.ingest_pix --help."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import numpy as np
import requests

from .get_data import COLUNAS_PIX, URL_PIX, consultar_pix, parametros_consulta
from ..transform.etl import add_uf

DESTINO_PADRAO = Path(__file__).resolve().parents[2] / "data" / "pix_municipios"


def preparar_dataset(dados, coletado_em, competencia=None):
    registros = dados["value"]
    if not registros:
        raise ValueError("A consulta não retornou registros; nenhum dataset será salvo.")
    if any(not isinstance(linha, dict) or set(COLUNAS_PIX) - linha.keys() for linha in registros):
        raise ValueError("A API retornou registros sem todas as colunas solicitadas.")
    df = pd.DataFrame(registros)[COLUNAS_PIX].copy()
    for coluna in ("AnoMes", "Municipio_Ibge", "Estado_Ibge"):
        df[coluna] = pd.to_numeric(df[coluna], errors="raise").astype("Int64")
        if coluna == "AnoMes" and df[coluna].isna().any():
            raise ValueError(f"Identificador ausente: {coluna}.")
    if not df["AnoMes"].astype(str).str.fullmatch(r"[0-9]{4}(0[1-9]|1[0-2])").all():
        raise ValueError("AnoMes deve conter seis dígitos no formato AAAAMM.")
    df["DataCompetencia"] = pd.to_datetime(df["AnoMes"].astype(str), format="%Y%m", errors="raise")
    if competencia is not None and not df["AnoMes"].eq(int(competencia)).all():
        raise ValueError("A API retornou competências diferentes do filtro solicitado.")
    identificados = df[df["Municipio_Ibge"].notna()]
    if identificados.duplicated(["AnoMes", "Municipio_Ibge"]).any():
        raise ValueError("Há registros duplicados por AnoMes e Municipio_Ibge.")
    for coluna in COLUNAS_PIX:
        if coluna.startswith(("VL_", "QT_")):
            df[coluna] = pd.to_numeric(df[coluna], errors="raise")
            if not np.isfinite(df[coluna].dropna()).all():
                raise ValueError(f"Medida não finita: {coluna}.")
            if df[coluna].dropna().lt(0).any():
                raise ValueError(f"Medida negativa: {coluna}.")
            if coluna.startswith("QT_"):
                df[coluna] = df[coluna].astype("Int64")
    df = add_uf(df)
    df["LocalizacaoIdentificada"] = (
        df["Municipio_Ibge"].notna() & df["Estado_Ibge"].notna() & df["UF"].notna()
    )
    df["Ano"] = df["DataCompetencia"].dt.year.astype("Int64")
    df["Mes"] = df["DataCompetencia"].dt.month.astype("Int64")
    df["ColetadoEmUTC"] = pd.Timestamp(coletado_em)
    return df.sort_values(["AnoMes", "Municipio_Ibge"]).reset_index(drop=True)


def ingerir(data_base="202011", limite=500, competencia=None, destino=DESTINO_PADRAO):
    parametros = parametros_consulta(data_base, limite, competencia)
    dados = consultar_pix(data_base, limite, competencia)
    coletado_em = datetime.now(timezone.utc).isoformat()
    df = preparar_dataset(dados, coletado_em, competencia)
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    # Cada execução ganha sua própria pasta; não sobrescreve coletas anteriores.
    pasta = destino / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    pasta.mkdir()
    metadados = {
        "fonte": URL_PIX,
        "parametros": parametros,
        "coletado_em_utc": coletado_em,
        "quantidade_registros": len(df),
        "competencias": sorted(int(v) for v in df["AnoMes"].unique()),
        "municipios_distintos": int(df["Municipio_Ibge"].nunique()),
        "registros_sem_localizacao": int((~df["LocalizacaoIdentificada"]).sum()),
        "limite_atingido": limite is not None and len(df) >= limite,
        "cobertura_nacional_validada": False,
        "colunas": {coluna: str(tipo) for coluna, tipo in df.dtypes.items()},
    }
    df.to_parquet(pasta / "transacoes_pix.parquet", index=False)
    for nome, conteudo in (("resposta.json", dados), ("metadados.json", metadados)):
        (pasta / nome).write_text(json.dumps(conteudo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Dataset salvo em {pasta} ({len(df)} registros).")
    if metadados["limite_atingido"]:
        print("Limite solicitado atingido: os resultados podem estar truncados.")
    return pasta


def main():
    parser = argparse.ArgumentParser(description="Coleta Pix municipal com competência e metadados de origem.")
    parser.add_argument("--data-base", default="202011", help="Data inicial AAAAMM (padrão: 202011).")
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--limite", type=int, default=500, help="Máximo solicitado de registros (padrão: 500).")
    grupo.add_argument("--sem-limite", action="store_true", help="Omite $top; não garante cobertura completa.")
    parser.add_argument("--competencia", help="Filtra exatamente um AnoMes (AAAAMM).")
    parser.add_argument("--destino", type=Path, default=DESTINO_PADRAO)
    args = parser.parse_args()
    try:
        ingerir(args.data_base, None if args.sem_limite else args.limite, args.competencia, args.destino)
    except (requests.RequestException, ValueError, OSError) as erro:
        parser.exit(1, f"Falha na ingestão: {erro}\n")


if __name__ == "__main__":
    main()
