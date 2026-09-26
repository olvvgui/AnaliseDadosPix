import json
from pathlib import Path


def save_data(dados: dict | None, caminho: Path) -> Path | None:
    if dados is None:
        print("Nenhum dado foi recebido; arquivo não salvo.")
        return None

    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(
        json.dumps(dados, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Dados salvos em: {caminho}")
    return caminho
