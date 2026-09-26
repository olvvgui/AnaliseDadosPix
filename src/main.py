import argparse
from pathlib import Path

from ingestion.get_data import get_data
from ingestion.save_data import save_data
import analisys
from transform.etl import add_regiao, add_uf, read_json, to_parquet


RAIZ_PROJETO = Path(__file__).resolve().parent.parent
CAMINHO_JSON = RAIZ_PROJETO / "data" / "raw" / "transacoes_pix.json"
CAMINHO_PARQUET = RAIZ_PROJETO / "data" / "processed" / "transacoes_pix.parquet"

def main():
    parser = argparse.ArgumentParser(description="Trata dados Pix e executa análises por tema.")
    parser.add_argument("--local", action="store_true", help="Usa o JSON existente sem consultar a API.")
    parser.add_argument("--tema", choices=sorted(analisys.ANALISES), help="Executa somente este tema.")
    args = parser.parse_args()
    caminho_json = CAMINHO_JSON if args.local else save_data(dados=get_data(), caminho=CAMINHO_JSON)
    if caminho_json is None:
        return

    raw_df = read_json(caminho_json)
    df_tratado = add_uf(raw_df)
    df_tratado = add_regiao(df_tratado)
    to_parquet(df_tratado, CAMINHO_PARQUET)
    print(f"Dados tratados salvos em: {CAMINHO_PARQUET}")

    for tema, funcoes in analisys.ANALISES.items():
        if args.tema and tema != args.tema:
            continue
        for funcao in funcoes:
            df_analise = funcao(df_tratado)
            caminho = RAIZ_PROJETO / "data" / "processed" / "analises" / tema / f"{funcao.__name__}.parquet"
            to_parquet(df_analise, caminho)
            print(f"Análise salva em: {caminho}")


if __name__ == "__main__":
    main()
