"""Carga das bases brutas do desafio Itapema.

Esta rodada faz apenas descoberta: os CSVs sao lidos como texto puro
(dtype=str, keep_default_na=False) para que a varredura de inconsistencias
enxergue exatamente o que esta no arquivo -- `<NA>`, strings vazias, `none`,
`0.0` etc. Nenhuma conversao de tipo ou limpeza acontece aqui.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIR_BASES = RAIZ / "Desafio" / "Bases"
DIR_INTERIM = RAIZ / "data" / "interim"

ARQUIVOS = {
    "details": "Details_Itapema.csv",
    "mesh": "Mesh_Ids_Data_Itapema.csv",
    "hosts": "Hosts_ids_Itapema.csv",
    "price": "Price_AV_Itapema.csv",
    "vivareal": "VivaReal_Itapema.csv",
}

# Chave (ou combinacao de chaves) esperada por base, usada na checagem de duplicatas.
CHAVES = {
    "details": ["airbnb_listing_id"],
    "mesh": ["airbnb_listing_id"],
    "hosts": ["owner_id"],
    "price": ["airbnb_listing_id", "date", "aquisition_date"],
    "vivareal": ["listing_id"],
}


def carregar_bruto() -> dict[str, pd.DataFrame]:
    """Le os 5 CSVs como texto puro, sem interpretar nulos nem tipos.

    Retorna um dict {"details","mesh","hosts","price","vivareal"} -> DataFrame.
    """
    bases: dict[str, pd.DataFrame] = {}
    for nome, arquivo in ARQUIVOS.items():
        caminho = DIR_BASES / arquivo
        bases[nome] = pd.read_csv(
            caminho,
            dtype=str,
            keep_default_na=False,
            na_filter=False,
        )
    return bases


def carregar_interim() -> dict[str, pd.DataFrame]:
    """Le os 5 parquet limpos de data/interim/ (saida da Etapa 1b).

    Retorna um dict {"details","mesh","hosts","price","vivareal"} -> DataFrame.
    """
    return {
        nome: pd.read_parquet(DIR_INTERIM / f"{nome}.parquet")
        for nome in ARQUIVOS
    }


if __name__ == "__main__":
    for nome, df in carregar_bruto().items():
        print(f"{nome:10s} {df.shape[0]:>7d} linhas x {df.shape[1]:>2d} colunas")
