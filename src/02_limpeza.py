"""Etapa 1b -- Limpeza.

Le os CSVs brutos (nunca os sobrescreve) e grava versoes limpas em
`data/interim/*.parquet`, aplicando SOMENTE as regras aprovadas no checkpoint
da Etapa 1a. Ao final imprime (e salva em `outputs/reports/limpeza.md`) um
relatorio do que mudou.

Regras aprovadas
----------------
Geral
  - `*_id` como string; datas como datetime; numericos convertidos; tokens de
    ausencia ("<NA>", "", "none", ...) viram NaN.
Details
  - dropar `latitude`/`longitude` (100% "0.0" -> geo vem do Mesh) e `min_nights`
    (100% zero).
  - flags: `sem_avaliacao` (0 reviews e todos os ratings 0) e `ativo` (tem
    registro em Price_AV). Nenhuma linha e removida.
  - campo `perfil` = listing_type + faixa de quartos.
Mesh
  - normalizar grafias de `suburb`; none/vazio/Lameiro/Itapema -> "Sem bairro".
Hosts
  - dropar `response_rate_shown` e `response_time_shown` (100% <NA>).
  - NAO deduplicar: todas as linhas sao mantidas.
Price_AV
  - somente conversao de tipos; nenhuma linha removida, nenhuma coluna criada.
VivaReal
  - remover duplicatas (linha inteira e por `listing_id`).
  - manter apenas `listing_type` in {apartamento, casa}.
  - normalizar `suburb`; campo `perfil`. Outliers NAO sao aparados.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from bases import carregar_bruto
from comum import (
    TOKENS_FALTANTES,
    montar_perfil,
    normalizar_suburb,
    para_booleano,
    para_data,
    para_numero,
)

RAIZ = Path(__file__).resolve().parent.parent
DIR_INTERIM = RAIZ / "data" / "interim"
REL = RAIZ / "outputs" / "reports" / "limpeza.md"

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    print(txt)


def tokens_para_nan(df: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Substitui tokens de ausencia por NaN em todas as colunas de texto."""
    n_antes = int(df.isin(TOKENS_FALTANTES).sum().sum())
    df = df.replace(TOKENS_FALTANTES, pd.NA)
    return df, n_antes


# --------------------------------------------------------------------------- #
def limpar_details(df: pd.DataFrame, ids_price: set[str]) -> pd.DataFrame:
    log("## Details")
    n0, c0 = df.shape
    df, n_tok = tokens_para_nan(df)

    ids = ["airbnb_listing_id", "owner_id"]
    df[ids] = df[ids].astype("string")

    num_cols = [
        "number_of_bathrooms", "number_of_bedrooms", "number_of_beds",
        "number_of_guests", "number_of_reviews", "cleaning_fee", "star_rating",
        "picture_count", "guest_satisfaction_overall", "accuracy_rating",
        "checkin_rating", "cleanliness_rating", "communication_rating",
        "location_rating", "value_rating",
    ]
    for c in num_cols:
        df[c] = para_numero(df[c])

    bool_cols = ["can_instant_book", "is_professional", "is_new_listing", "is_guest_favorite"]
    for c in bool_cols:
        df[c] = para_booleano(df[c])

    df["aquisition_date"] = para_data(df["aquisition_date"])

    dropadas = ["latitude", "longitude", "min_nights"]
    df = df.drop(columns=dropadas)

    ratings = ["star_rating", "accuracy_rating", "checkin_rating", "cleanliness_rating",
               "communication_rating", "location_rating", "value_rating",
               "guest_satisfaction_overall"]
    df["sem_avaliacao"] = (df["number_of_reviews"].fillna(0) == 0) & \
                          (df[ratings].fillna(0).eq(0).all(axis=1))
    df["ativo"] = df["airbnb_listing_id"].isin(ids_price)
    df["perfil"] = montar_perfil(df["listing_type"], df["number_of_bedrooms"])

    log(f"- linhas: {n0} -> {len(df)} (nenhuma removida)")
    log(f"- colunas: {c0} -> {df.shape[1]} (dropadas: {', '.join(dropadas)}; "
        f"adicionadas: sem_avaliacao, ativo, perfil)")
    log(f"- tokens de ausencia convertidos p/ NaN: {n_tok}")
    log(f"- convertidas p/ numero: {len(num_cols)} colunas | p/ booleano: {len(bool_cols)} | "
        f"p/ data: aquisition_date")
    log(f"- sem_avaliacao = True: {int(df['sem_avaliacao'].sum())} "
        f"({100 * df['sem_avaliacao'].mean():.1f}%)")
    log(f"- ativo = True: {int(df['ativo'].sum())} ({100 * df['ativo'].mean():.1f}%)")
    log("- distribuicao de `perfil` (top 12):")
    for perfil, n in df["perfil"].value_counts().head(12).items():
        log(f"    {perfil:<28} {n}")
    log()
    return df


def limpar_mesh(df: pd.DataFrame) -> pd.DataFrame:
    log("## Mesh")
    n0, c0 = df.shape
    df, n_tok = tokens_para_nan(df)
    df["airbnb_listing_id"] = df["airbnb_listing_id"].astype("string")
    df["latitude"] = para_numero(df["latitude"])
    df["longitude"] = para_numero(df["longitude"])
    df["aquisition_date"] = para_data(df["aquisition_date"])

    antes = df["suburb"].fillna("").astype(str)
    df["suburb"], trocas = normalizar_suburb(df["suburb"])
    n_troc = int((antes != df["suburb"]).sum())

    log(f"- linhas: {n0} -> {len(df)} (nenhuma removida)")
    log(f"- tokens de ausencia convertidos p/ NaN: {n_tok}")
    log(f"- `suburb`: {df['suburb'].nunique()} grafias apos normalizacao; "
        f"{n_troc} linhas renomeadas")
    for o, c in sorted(trocas.items()):
        log(f"    {o!r:<28} -> {c!r}")
    log("- contagem por `suburb` (pos-normalizacao):")
    for s, n in df["suburb"].value_counts(dropna=False).items():
        log(f"    {str(s):<28} {n}")
    log()
    return df


def limpar_hosts(df: pd.DataFrame) -> pd.DataFrame:
    log("## Hosts")
    n0, c0 = df.shape
    df, n_tok = tokens_para_nan(df)
    df["owner_id"] = df["owner_id"].astype("string")
    for c in ["number_of_reviews_host", "star_rating_host", "years_host", "months_host"]:
        df[c] = para_numero(df[c])
    for c in ["is_superhost", "is_verified"]:
        df[c] = para_booleano(df[c])
    df["host_snapshot_date"] = para_data(df["host_snapshot_date"])

    dropadas = ["response_rate_shown", "response_time_shown"]
    df = df.drop(columns=dropadas)

    log(f"- linhas: {n0} -> {len(df)} (nenhuma removida; {df['owner_id'].nunique()} owner_id "
        f"distintos, duplicatas mantidas)")
    log(f"- colunas: {c0} -> {df.shape[1]} (dropadas: {', '.join(dropadas)})")
    log(f"- tokens de ausencia convertidos p/ NaN: {n_tok}")
    log()
    return df


def limpar_price(df: pd.DataFrame) -> pd.DataFrame:
    log("## Price_AV")
    n0, c0 = df.shape
    df["airbnb_listing_id"] = df["airbnb_listing_id"].astype("string")
    df["date"] = para_data(df["date"])
    df["price"] = para_numero(df["price"])
    df["aquisition_date"] = para_data(df["aquisition_date"])

    log(f"- linhas: {n0} -> {len(df)} (nenhuma removida)")
    log(f"- colunas: {c0} -> {df.shape[1]} (nenhuma alterada; apenas conversao de tipos)")
    log(f"- `date`: {df['date'].min().date()} a {df['date'].max().date()} | "
        f"nao parseaveis: {int(df['date'].isna().sum())}")
    log(f"- `price`: nulos {int(df['price'].isna().sum())}")
    log()
    return df


def limpar_vivareal(df: pd.DataFrame) -> pd.DataFrame:
    log("## VivaReal")
    n0, c0 = df.shape
    df, n_tok = tokens_para_nan(df)

    dup_linha = int(df.duplicated().sum())
    df = df.drop_duplicates()
    dup_id = int(df.duplicated(subset=["listing_id"]).sum())
    df = df.drop_duplicates(subset=["listing_id"], keep="first")
    n_apos_dedup = len(df)

    tipos_fora = df.loc[~df["listing_type"].isin(["apartamento", "casa"]), "listing_type"]
    contagem_fora = tipos_fora.value_counts().to_dict()
    df = df[df["listing_type"].isin(["apartamento", "casa"])].copy()

    df["listing_id"] = df["listing_id"].astype("string")
    num_cols = ["sale_price", "rental_price", "yearly_iptu", "monthly_condo_fee",
                "usable_area", "bathrooms", "bedrooms", "parking_spaces"]
    for c in num_cols:
        df[c] = para_numero(df[c])
    df["aquisition_date"] = para_data(df["aquisition_date"])

    antes = df["suburb"].fillna("").astype(str)
    df["suburb"], trocas = normalizar_suburb(df["suburb"])
    n_troc = int((antes != df["suburb"]).sum())

    df["perfil"] = montar_perfil(df["listing_type"], df["bedrooms"])

    log(f"- linhas: {n0} -> {len(df)}")
    log(f"    - duplicatas de linha inteira removidas: {dup_linha}")
    log(f"    - duplicatas adicionais por listing_id removidas: {dup_id}")
    log(f"    - apos dedup: {n_apos_dedup}")
    log(f"    - removidas por listing_type != apartamento/casa: "
        f"{n_apos_dedup - len(df)} ({contagem_fora})")
    log(f"- colunas: {c0} -> {df.shape[1]} (adicionada: perfil)")
    log(f"- tokens de ausencia convertidos p/ NaN: {n_tok}")
    log(f"- convertidas p/ numero: {len(num_cols)} colunas (outliers mantidos, sem aparo)")
    log(f"- `suburb`: {df['suburb'].nunique()} grafias apos normalizacao; "
        f"{n_troc} linhas renomeadas")
    for o, c in sorted(trocas.items()):
        log(f"    {o!r:<28} -> {c!r}")
    log(f"- `monthly_condo_fee` ausente: {int(df['monthly_condo_fee'].isna().sum())} "
        f"({100 * df['monthly_condo_fee'].isna().mean():.1f}%) | "
        f"`yearly_iptu` ausente: {int(df['yearly_iptu'].isna().sum())} "
        f"({100 * df['yearly_iptu'].isna().mean():.1f}%)")
    log("- distribuicao de `perfil` (top 12):")
    for perfil, n in df["perfil"].value_counts().head(12).items():
        log(f"    {perfil:<28} {n}")
    log()
    return df


# --------------------------------------------------------------------------- #
def main() -> None:
    bruto = carregar_bruto()
    ids_price = set(bruto["price"]["airbnb_listing_id"])

    log("# Relatorio de limpeza — Etapa 1b")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Fonte: CSVs brutos em Desafio/Bases/ "
        f"(nao modificados). Saida: data/interim/*.parquet._")
    log()

    saidas = {
        "details": limpar_details(bruto["details"], ids_price),
        "mesh": limpar_mesh(bruto["mesh"]),
        "hosts": limpar_hosts(bruto["hosts"]),
        "price": limpar_price(bruto["price"]),
        "vivareal": limpar_vivareal(bruto["vivareal"]),
    }

    DIR_INTERIM.mkdir(parents=True, exist_ok=True)
    log("## Arquivos gravados")
    for nome, df in saidas.items():
        caminho = DIR_INTERIM / f"{nome}.parquet"
        df.to_parquet(caminho, index=False)
        log(f"- {caminho.relative_to(RAIZ)}  ({df.shape[0]} linhas x {df.shape[1]} colunas)")

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
