"""Etapa 1a -- Descoberta / varredura de inconsistencias.

Le as 5 bases brutas (texto puro) e gera um relatorio unico em
`outputs/reports/inconsistencias.md`. NAO modifica dados, NAO escreve parquet.

O objetivo e listar tudo que precisa de decisao antes de qualquer limpeza:
grafias divergentes, nulos/`<NA>`/zeros suspeitos, tipos, duplicatas e
divergencias entre bases.
"""

from __future__ import annotations

import io
import unicodedata
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from bases import CHAVES, carregar_bruto

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "outputs" / "reports" / "inconsistencias.md"

# Tokens que representam "sem valor" e queremos contar explicitamente.
TOKENS_FALTANTES = ["", "<NA>", "none", "None", "nan", "NaN", "null", "NULL", "NA"]

# Colunas de texto livre: nao vale listar todos os valores, so cardinalidade + exemplos.
TEXTO_LIVRE = {
    "url", "link_url", "ad_name", "ad_description", "space", "house_rules",
    "amenities", "safety_features", "listing_title", "advertiser_name",
    "airbnb_listing_id", "owner_id", "listing_id", "owner",
    "latitude", "longitude", "aquisition_date", "host_snapshot_date",
}

# Colunas que sempre queremos ver como lista categorica completa, mesmo se numericas.
FORCAR_CATEGORICO = {
    "suburb", "number_of_bedrooms", "number_of_bathrooms", "number_of_beds",
    "number_of_guests", "bedrooms", "bathrooms", "parking_spaces",
    "min_nights", "years_host", "months_host",
}

L: list[str] = []  # linhas do relatorio


def add(txt: str = "") -> None:
    L.append(txt)


def norm(s: str) -> str:
    """Minusculas, sem acento, sem espacos nas pontas -- para comparar grafias."""
    s = (s or "").strip().lower()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return s


def como_numero(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.replace(TOKENS_FALTANTES, np.nan), errors="coerce")


def fracao_numerica(serie: pd.Series) -> float:
    nao_vazio = serie[~serie.isin(TOKENS_FALTANTES)]
    if len(nao_vazio) == 0:
        return 0.0
    return como_numero(nao_vazio).notna().mean()


def tabela_faltantes(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    n = len(df)
    for col in df.columns:
        vc = df[col].value_counts()
        reg = {"coluna": col}
        total_falt = 0
        for tok in ["", "<NA>", "none", "nan", "null", "NA"]:
            c = int(vc.get(tok, 0))
            if c:
                reg[repr(tok) if tok == "" else tok] = c
            total_falt += c
        reg["% faltante"] = round(100 * total_falt / n, 1)
        if total_falt:
            linhas.append(reg)
    return pd.DataFrame(linhas).fillna("")


def resumo_numerico(df: pd.DataFrame, colunas: list[str]) -> pd.DataFrame:
    linhas = []
    for col in colunas:
        bruto = df[col]
        num = como_numero(bruto)
        nao_vazio = bruto[~bruto.isin(TOKENS_FALTANTES)]
        nao_numerico = int((~nao_vazio.isin(TOKENS_FALTANTES) & como_numero(nao_vazio).isna()).sum())
        vals = num.dropna()
        linhas.append({
            "coluna": col,
            "n": int(vals.shape[0]),
            "vazios": int(bruto.isin(TOKENS_FALTANTES).sum()),
            "nao_num": nao_numerico,
            "min": round(vals.min(), 2) if len(vals) else "",
            "p1": round(vals.quantile(0.01), 2) if len(vals) else "",
            "p25": round(vals.quantile(0.25), 2) if len(vals) else "",
            "mediana": round(vals.median(), 2) if len(vals) else "",
            "p75": round(vals.quantile(0.75), 2) if len(vals) else "",
            "p99": round(vals.quantile(0.99), 2) if len(vals) else "",
            "max": round(vals.max(), 2) if len(vals) else "",
            "zeros": int((vals == 0).sum()),
            "negativos": int((vals < 0).sum()),
        })
    return pd.DataFrame(linhas)


def md_tabela(df: pd.DataFrame) -> str:
    if df.empty:
        return "_(nada a reportar)_"
    return df.to_markdown(index=False)


def bloco_categorico(df: pd.DataFrame, col: str, limite: int = 60) -> None:
    vc = df[col].value_counts(dropna=False)
    add(f"**`{col}`** — {vc.shape[0]} valores distintos")
    if vc.shape[0] <= limite:
        tab = vc.rename_axis("valor").reset_index(name="n")
        tab["valor"] = tab["valor"].replace("", "'' (vazio)")
        add(md_tabela(tab))
    else:
        tab = vc.head(40).rename_axis("valor").reset_index(name="n")
        add(md_tabela(tab))
        add(f"_... {vc.shape[0] - 40} valores adicionais nao listados._")
    add()


# --------------------------------------------------------------------------- #
# Relatorio por base
# --------------------------------------------------------------------------- #
def secao_base(nome: str, df: pd.DataFrame) -> None:
    add(f"## Base `{nome}` — {df.shape[0]} linhas x {df.shape[1]} colunas")
    add()

    # Tipos: fracao de valores numericos por coluna
    tipos = pd.DataFrame({
        "coluna": df.columns,
        "frac_numerica": [round(fracao_numerica(df[c]), 3) for c in df.columns],
        "cardinalidade": [df[c].nunique(dropna=False) for c in df.columns],
    })
    add("### Colunas (fracao de valores que sao numero, cardinalidade)")
    add(md_tabela(tipos))
    add()

    # Faltantes
    add("### Tokens faltantes por coluna (so colunas com algum faltante)")
    add(md_tabela(tabela_faltantes(df)))
    add()

    # Numericas
    num_cols = [
        c for c in df.columns
        if c not in TEXTO_LIVRE and c not in FORCAR_CATEGORICO and fracao_numerica(df[c]) >= 0.8
    ]
    if num_cols:
        add("### Resumo das colunas numericas")
        add(md_tabela(resumo_numerico(df, num_cols)))
        add()

    # Categoricas de interesse
    cat_cols = [
        c for c in df.columns
        if c not in TEXTO_LIVRE and (c in FORCAR_CATEGORICO or fracao_numerica(df[c]) < 0.8)
    ]
    if cat_cols:
        add("### Valores categoricos")
        add()
        for c in cat_cols:
            limite = 200 if c == "suburb" else 60
            bloco_categorico(df, c, limite=limite)

    # Texto livre: so cardinalidade + exemplos
    tl = [c for c in df.columns if c in TEXTO_LIVRE and c in df.columns]
    if tl:
        add("### Colunas de texto livre / identificadores (cardinalidade + exemplos)")
        linhas = []
        for c in tl:
            ex = df[c][~df[c].isin(TOKENS_FALTANTES)].head(2).tolist()
            linhas.append({
                "coluna": c,
                "distintos": df[c].nunique(dropna=False),
                "vazios": int(df[c].isin(TOKENS_FALTANTES).sum()),
                "exemplos": " | ".join(str(x)[:50] for x in ex),
            })
        add(md_tabela(pd.DataFrame(linhas)))
        add()

    # Duplicatas
    add("### Duplicatas")
    dup_linhas = int(df.duplicated().sum())
    add(f"- Linhas inteiras duplicadas: **{dup_linhas}**")
    chave = CHAVES.get(nome, [])
    if chave and set(chave).issubset(df.columns):
        dup_chave = int(df.duplicated(subset=chave).sum())
        add(f"- Duplicadas pela chave `{' + '.join(chave)}`: **{dup_chave}**")
    add()


# --------------------------------------------------------------------------- #
# Analises especificas
# --------------------------------------------------------------------------- #
def especifico_price(price: pd.DataFrame) -> None:
    add("## Especifico — `price` (Price_AV)")
    add()
    dia_captura = price["aquisition_date"].str.slice(0, 10)
    add("### Capturas (pela DATA de `aquisition_date`)")
    add(md_tabela(dia_captura.value_counts().rename_axis("dia_captura").reset_index(name="n")))
    add()

    caps_por_listing = price.groupby("airbnb_listing_id")["aquisition_date"].apply(
        lambda s: s.str.slice(0, 10).nunique()
    )
    add("### Nº de dias de captura por listing")
    add(md_tabela(caps_por_listing.value_counts().sort_index()
                  .rename_axis("dias_de_captura").reset_index(name="n_listings")))
    add(f"- Listings distintos em Price: **{price['airbnb_listing_id'].nunique()}**")
    add()

    data = pd.to_datetime(price["date"], errors="coerce")
    add("### Datas de estadia (`date`)")
    add(f"- Min: {data.min()}  |  Max: {data.max()}  |  Nao parseaveis: {int(data.isna().sum())}")
    mes = data.dt.to_period("M").astype(str)
    add(md_tabela(mes.value_counts().sort_index().rename_axis("mes_estadia").reset_index(name="n")))
    add()

    preco = como_numero(price["price"])
    add("### Preco")
    add(f"- Nulos/nao numericos: {int(preco.isna().sum())}  |  zeros: {int((preco == 0).sum())}"
        f"  |  negativos: {int((preco < 0).sum())}")
    add(f"- min {preco.min():.2f} | mediana {preco.median():.2f} | p99 {preco.quantile(0.99):.2f}"
        f" | max {preco.max():.2f}")
    add()


def especifico_details(details: pd.DataFrame) -> None:
    add("## Especifico — `details` (Details)")
    add()
    add("### Distribuicao de `number_of_bedrooms` (base para as faixas de perfil)")
    add(md_tabela(details["number_of_bedrooms"].value_counts(dropna=False)
                  .rename_axis("quartos").reset_index(name="n").sort_values("quartos")))
    add()

    ratings = ["star_rating", "accuracy_rating", "checkin_rating", "cleanliness_rating",
               "communication_rating", "location_rating", "value_rating",
               "guest_satisfaction_overall"]
    r = details[ratings].apply(como_numero)
    todos_zero = (r.fillna(0) == 0).all(axis=1)
    sem_reviews = como_numero(details["number_of_reviews"]).fillna(0) == 0
    add("### Listings sem avaliacao")
    add(f"- Com TODOS os ratings = 0: **{int(todos_zero.sum())}** de {len(details)}")
    add(f"- Com `number_of_reviews` = 0: **{int(sem_reviews.sum())}**")
    add(f"- `star_rating` = 0: **{int((como_numero(details['star_rating']).fillna(0) == 0).sum())}**")
    add()

    lt = details["listing_type"]
    add("### `listing_type` x faixa de quartos (previa do campo `perfil`)")
    q = como_numero(details["number_of_bedrooms"])
    faixa = pd.cut(q, [-1, 0, 1, 2, 3, 100],
                   labels=["Studio/0q", "1q", "2q", "3q", "4q+"])
    add(md_tabela(pd.crosstab(lt, faixa).reset_index()))
    add()


def especifico_vivareal(viva: pd.DataFrame) -> None:
    add("## Especifico — `vivareal` (VivaReal)")
    add()
    for col in ["business_types", "property_type", "listing_type", "rental_period", "portal"]:
        add(md_tabela(viva[col].value_counts(dropna=False)
                      .rename_axis(col).reset_index(name="n")))
        add()

    sale = como_numero(viva["sale_price"])
    add("### `sale_price`")
    add(f"- Vazio/nao numerico: {int(sale.isna().sum())} | zero: {int((sale == 0).sum())}")
    add(f"- min {sale.min():.0f} | p25 {sale.quantile(.25):.0f} | mediana {sale.median():.0f}"
        f" | p75 {sale.quantile(.75):.0f} | p99 {sale.quantile(.99):.0f} | max {sale.max():.0f}")
    add()

    for col in ["monthly_condo_fee", "yearly_iptu"]:
        preenchido = ~viva[col].isin(TOKENS_FALTANTES)
        add(f"- `{col}` preenchido em **{int(preenchido.sum())}** de {len(viva)} linhas")
    add()

    bq = como_numero(viva["bedrooms"])
    bt = como_numero(viva["bathrooms"])
    add("### `bathrooms` vs `bedrooms`")
    add(f"- Linhas com `bathrooms` > `bedrooms`: **{int((bt > bq).sum())}**")
    add(f"- Linhas com `bathrooms` >= 2x `bedrooms`: **{int((bt >= 2 * bq).sum())}**")
    add(md_tabela(pd.crosstab(bq, bt).reset_index().rename(columns={"bedrooms": "quartos \\ banheiros"})))
    add()

    area = como_numero(viva["usable_area"])
    add("### `usable_area`")
    add(f"- min {area.min():.0f} | p1 {area.quantile(.01):.0f} | mediana {area.median():.0f}"
        f" | p99 {area.quantile(.99):.0f} | max {area.max():.0f}")
    add(f"- Area <= 10 m2: {int((area <= 10).sum())} | Area > 1000 m2: {int((area > 1000).sum())}")
    add()

    add(f"- Duplicatas por `link_url`: **{int(viva.duplicated(subset=['link_url']).sum())}**")
    add()


# --------------------------------------------------------------------------- #
# Cruzamentos entre bases
# --------------------------------------------------------------------------- #
def cruzamentos(bases: dict[str, pd.DataFrame]) -> None:
    details, mesh, hosts, price, viva = (
        bases["details"], bases["mesh"], bases["hosts"], bases["price"], bases["vivareal"]
    )
    add("## Cruzamentos entre bases")
    add()

    # --- Suburbs: mesh vs vivareal ---
    add("### `suburb`: Mesh vs VivaReal (agrupado por grafia normalizada)")
    m = mesh["suburb"].value_counts()
    v = viva["suburb"].value_counts()
    reg: dict[str, dict] = {}
    for valor, n in m.items():
        k = norm(valor)
        reg.setdefault(k, {"mesh": [], "vivareal": []})
        reg[k]["mesh"].append(f"{valor!r} ({n})")
    for valor, n in v.items():
        k = norm(valor)
        reg.setdefault(k, {"mesh": [], "vivareal": []})
        reg[k]["vivareal"].append(f"{valor!r} ({n})")
    tab = pd.DataFrame([
        {
            "normalizado": k,
            "grafias Mesh": ", ".join(d["mesh"]) or "—",
            "grafias VivaReal": ", ".join(d["vivareal"]) or "—",
            "so em uma base": "SIM" if not d["mesh"] or not d["vivareal"] else "",
        }
        for k, d in sorted(reg.items())
    ])
    add(md_tabela(tab))
    add()

    # --- IDs Airbnb ---
    d_ids = set(details["airbnb_listing_id"])
    m_ids = set(mesh["airbnb_listing_id"])
    p_ids = set(price["airbnb_listing_id"])
    add("### Chaves `airbnb_listing_id`")
    add(f"- Em Details mas nao em Mesh: **{len(d_ids - m_ids)}**")
    add(f"- Em Mesh mas nao em Details: **{len(m_ids - d_ids)}**")
    add(f"- Em Price mas nao em Details: **{len(p_ids - d_ids)}**")
    add(f"- Listings 'ativos' (Details presentes em Price): **{len(d_ids & p_ids)}** "
        f"de {len(d_ids)} ({100 * len(d_ids & p_ids) / len(d_ids):.1f}%)")
    add()

    # --- owner_id ---
    do = set(details["owner_id"])
    ho = set(hosts["owner_id"])
    add("### Chaves `owner_id`")
    add(f"- Em Details mas nao em Hosts: **{len(do - ho)}**")
    add(f"- Em Hosts mas nao em Details: **{len(ho - do)}**")
    add()


# --------------------------------------------------------------------------- #
def main() -> None:
    bases = carregar_bruto()

    add("# Relatorio de inconsistencias — Etapa 1a (descoberta)")
    add()
    add(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Leitura crua (texto puro), "
        f"sem nenhuma modificacao nos dados._")
    add()
    add("> **Nada foi normalizado, convertido ou removido.** Este relatorio existe para "
        "decidir, item a item, o que fazer na Etapa 1b (limpeza).")
    add()

    for nome in ["details", "mesh", "hosts", "price", "vivareal"]:
        secao_base(nome, bases[nome])

    especifico_price(bases["price"])
    especifico_details(bases["details"])
    especifico_vivareal(bases["vivareal"])
    cruzamentos(bases)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text("\n".join(L), encoding="utf-8")
    print(f"Relatorio escrito em {SAIDA.relative_to(RAIZ)} ({len(L)} linhas)")


if __name__ == "__main__":
    main()
