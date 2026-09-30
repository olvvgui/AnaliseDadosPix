"""Executa análises por competência, sem misturar meses."""

import argparse
from pathlib import Path
import sys
import requests

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src import analisys
from src.ingestion.ingest_pix import ingerir
from src.ingestion.get_data import validar_competencia
from src.reporting.build import DEFAULT_INPUT, carregar
from src.transform.etl import to_parquet

ROOT = Path(__file__).resolve().parents[1]


def executar(entrada, destino, tema=None, competencia=None):
    df = carregar(entrada)
    if competencia:
        validar_competencia(competencia)
        df = df[df["AnoMes"] == int(competencia)]
    if df.empty:
        raise ValueError("Não há dados para a competência selecionada.")
    for mes, grupo in df.groupby("AnoMes"):
        for nome, funcoes in analisys.ANALISES.items():
            if tema and nome != tema:
                continue
            for funcao in funcoes:
                resultado = funcao(grupo.reset_index(drop=True))
                caminho = Path(destino) / str(mes) / nome / f"{funcao.__name__}.parquet"
                to_parquet(resultado, caminho)
                print(f"Análise: {caminho}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", action="store_true", help="Usa o snapshot versionado sem acessar a rede.")
    parser.add_argument("--entrada", type=Path, help="JSON, JSON.gz ou Parquet com AnoMes.")
    parser.add_argument("--destino", type=Path, default=ROOT / "data/processed/analises")
    parser.add_argument("--tema", choices=sorted(analisys.ANALISES))
    parser.add_argument("--competencia", help="Filtra uma competência AAAAMM.")
    args = parser.parse_args()
    try:
        entrada = args.entrada
        if entrada is None:
            entrada = DEFAULT_INPUT if args.local else ingerir(competencia=args.competencia) / "transacoes_pix.parquet"
        executar(entrada, args.destino, args.tema, args.competencia)
    except (ValueError, KeyError, OSError, requests.RequestException) as exc:
        parser.exit(1, f"Falha na análise: {exc}\n")


if __name__ == "__main__":
    main()
