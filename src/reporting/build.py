"""Gera um dashboard HTML autocontido: python -m src.reporting.build."""

import argparse
import gzip
import json
from pathlib import Path

import pandas as pd

from ..analisys.indicadores import indicadores_base
from ..analisys.outliers import outliers_por_estado
from ..ingestion.ingest_pix import preparar_dataset

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = ROOT / "data/sample/pix_202011.json.gz"


def carregar(caminho):
    caminho = Path(caminho)
    if caminho.suffix == ".parquet":
        df = pd.read_parquet(caminho)
        dados = {"value": json.loads(df.to_json(orient="records"))}
    else:
        texto = gzip.decompress(caminho.read_bytes()).decode("utf-8") if caminho.suffix == ".gz" else caminho.read_text(encoding="utf-8")
        dados = json.loads(texto)
    # A competência deve vir da fonte, nunca ser inferida do nome do arquivo.
    return preparar_dataset(dados, "1970-01-01T00:00:00+00:00").drop(columns="ColetadoEmUTC")


def preparar_relatorio(df):
    df = df.copy().reset_index(drop=True)
    # Sem localização, não há referência estadual para outliers.
    avaliados = outliers_por_estado(df[df["LocalizacaoIdentificada"]])
    colunas = ["AnoMes", "Municipio_Ibge", "Score_ValorPago", "Score_TicketMedio", "Avaliado_ValorPago", "Avaliado_TicketMedio", "Outlier"]
    df = df.merge(avaliados[colunas], on=["AnoMes", "Municipio_Ibge"], how="left", validate="many_to_one")
    for coluna in ["Outlier", "Avaliado_ValorPago", "Avaliado_TicketMedio"]:
        df[coluna] = df[coluna].fillna(False).astype(bool)
    return df


def gerar(entrada=DEFAULT_INPUT, saida=ROOT / "docs/dashboard.html"):
    df = preparar_relatorio(carregar(entrada))
    metadados_path = Path(entrada).with_name("metadados.json")
    metadados = json.loads(metadados_path.read_text()) if metadados_path.exists() else {}
    payload = {
        "rows": json.loads(df.drop(columns=["DataCompetencia"], errors="ignore").to_json(orient="records")),
        "source": Path(entrada).name,
        "collected": metadados.get("coletado_em_utc", "Não informado"),
        "limited": metadados.get("limite_atingido", True),
        "coverage": "Cobertura nacional não certificada",
    }
    template = Path(__file__).with_name("template.html").read_text(encoding="utf-8")
    serialized = json.dumps(payload, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    html = template.replace("__PIX_PAYLOAD__", serialized)
    saida = Path(saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    saida.write_text(html, encoding="utf-8")
    indicadores_base(df).to_csv(saida.with_suffix(".csv"), index=False)
    print(f"Dashboard: {saida} | {len(df)} registros | {df['AnoMes'].nunique()} competência(s)")
    return saida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--saida", type=Path, default=ROOT / "docs/dashboard.html")
    args = parser.parse_args()
    try:
        gerar(args.entrada, args.saida)
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Não foi possível gerar o dashboard: {exc}\n")


if __name__ == "__main__":
    main()
