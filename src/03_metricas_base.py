"""Etapa 2 -- Metricas base (receita do periodo observado).

Le data/interim/*.parquet, calcula diaria, ocupacao inferida (duas variantes) e
dias reservados por listing, e agrega por bairro x perfil x mes / periodo.
Escreve tabelas em data/processed/ e um relatorio em outputs/reports/metricas_base.md.
Nao altera data/interim/. RECEITA nao e montada aqui -- fica para a Etapa 3.

Metodo (aprovado no checkpoint da Etapa 1a/1b)
---------------------------------------------
- 1 preco por (listing, data): a captura mais recente.
- Janela de inferencia: datas de estadia POSTERIORES a ultima captura do listing
  (~ apos 2025-01-20). Janeiro so cobre 21-31 -> `cobertura_parcial`.
- D1 = datas futuras presentes na PRIMEIRA captura do listing;
  D3 = datas futuras presentes na ULTIMA captura.
  dias_reservados = |D1 - D3| (sumiram);  apareceram = |D3 - D1|.
- ocupacao_inferida = dias_reservados / |D1|      (piso; so sumico conta como reserva)
- ocupacao_liquida  = (dias_reservados - apareceram) / |D1|   (pode ser negativa)
  Ambas so sao calculadas se |D1| >= 3 no mes; senao NaN.
- Metrica principal do periodo = fev-abr. Periodo total (com jan parcial) e referencia.
- Diaria da celula: mediana das diarias-listing entre TODOS os ativos.
  Ocupacao da celula: mediana entre listings com `tem_inferencia`.
- `amostra_pequena` = n_com_inferencia < 10.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

from bases import carregar_interim

RAIZ = Path(__file__).resolve().parent.parent
DIR_PROC = RAIZ / "data" / "processed"
REL = RAIZ / "outputs" / "reports" / "metricas_base.md"

MESES = ["2025-01", "2025-02", "2025-03", "2025-04"]
MESES_FEVABR = ["2025-02", "2025-03", "2025-04"]
MIN_D1 = 3          # |D1| minimo no mes para calcular ocupacao do listing
MIN_AMOSTRA = 10    # n_com_inferencia abaixo disso -> amostra_pequena

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    print(txt)


def md(df: pd.DataFrame) -> str:
    return "_(vazio)_" if df.empty else df.to_markdown(index=False)


# --------------------------------------------------------------------------- #
def preparar(price: pd.DataFrame, mesh: pd.DataFrame, details: pd.DataFrame):
    """Junta dimensoes, filtra meses/orfaos, marca capturas."""
    dims = mesh[["airbnb_listing_id", "suburb"]].merge(
        details[["airbnb_listing_id", "perfil", "listing_type"]],
        on="airbnb_listing_id", how="outer",
    )
    p = price.merge(dims, on="airbnb_listing_id", how="left")

    orfaos = sorted(p.loc[p["suburb"].isna() | p["perfil"].isna(), "airbnb_listing_id"].unique())
    p = p[p["suburb"].notna() & p["perfil"].notna()].copy()

    p["mes"] = p["date"].dt.to_period("M").astype(str)
    n_fora = int((~p["mes"].isin(MESES)).sum())
    p = p[p["mes"].isin(MESES)].copy()

    p["cap"] = p["aquisition_date"].dt.normalize()
    caps = p.groupby("airbnb_listing_id")["cap"].agg(
        primeira_captura="min", ultima_captura="max", n_capturas="nunique"
    )
    p = p.merge(caps, on="airbnb_listing_id", how="left")
    return p, dims, orfaos, n_fora


def diarias_por_listing_mes(p: pd.DataFrame) -> pd.DataFrame:
    """1 preco por (listing, data) = captura mais recente; agrega por listing x mes."""
    ult = (p.sort_values("aquisition_date")
             .groupby(["airbnb_listing_id", "date"], as_index=False)
             .tail(1))
    dia_lm = ult.groupby(["airbnb_listing_id", "mes"]).agg(
        n_datas_disp=("date", "nunique"),
        diaria_media=("price", "mean"),
        diaria_mediana=("price", "median"),
    ).reset_index()
    dia_periodo = ult.groupby("airbnb_listing_id").agg(
        diaria_media_periodo=("price", "mean"),
        diaria_mediana_periodo=("price", "median"),
    ).reset_index()
    return dia_lm, dia_periodo


def inferencia_por_listing_mes(p: pd.DataFrame) -> pd.DataFrame:
    """D1/D3 -> dias_reservados e apareceram por listing x mes (so listings multi-captura)."""
    multi = p["primeira_captura"] != p["ultima_captura"]
    fut = p[multi & (p["date"] > p["ultima_captura"])]

    d1 = (fut[fut["cap"] == fut["primeira_captura"]][["airbnb_listing_id", "mes", "date"]]
          .drop_duplicates())
    d3 = (fut[fut["cap"] == fut["ultima_captura"]][["airbnb_listing_id", "mes", "date"]]
          .drop_duplicates())

    m = d1.merge(d3, on=["airbnb_listing_id", "mes", "date"], how="outer", indicator=True)
    cont = (m.groupby(["airbnb_listing_id", "mes"])["_merge"]
              .value_counts().unstack(fill_value=0)
              .rename(columns={"left_only": "so_d1", "right_only": "so_d3", "both": "ambos"}))
    for c in ["so_d1", "so_d3", "ambos"]:
        if c not in cont:
            cont[c] = 0
    cont["d1"] = cont["so_d1"] + cont["ambos"]
    cont["d3"] = cont["so_d3"] + cont["ambos"]
    cont["dias_reservados"] = cont["so_d1"]
    cont["apareceram"] = cont["so_d3"]
    return cont[["d1", "d3", "dias_reservados", "apareceram"]].reset_index()


def montar_listing_mes(dia_lm, inf, p) -> pd.DataFrame:
    dims = p[["airbnb_listing_id", "suburb", "perfil", "listing_type",
              "n_capturas", "primeira_captura", "ultima_captura"]].drop_duplicates("airbnb_listing_id")
    lm = dia_lm.merge(dims, on="airbnb_listing_id", how="left")
    lm = lm.merge(inf, on=["airbnb_listing_id", "mes"], how="left")

    lm["cobertura_parcial"] = lm["mes"].eq("2025-01")
    ok = lm["d1"] >= MIN_D1
    lm["ocupacao_inferida"] = np.where(ok, lm["dias_reservados"] / lm["d1"], np.nan)
    lm["ocupacao_liquida"] = np.where(
        ok, (lm["dias_reservados"] - lm["apareceram"]) / lm["d1"], np.nan
    )
    lm["tem_inferencia"] = ok.fillna(False)
    return lm


def montar_listing_periodo(lm, dia_periodo, p) -> pd.DataFrame:
    dims = p[["airbnb_listing_id", "suburb", "perfil", "listing_type",
              "n_capturas"]].drop_duplicates("airbnb_listing_id")

    def soma(meses):
        s = (lm[lm["mes"].isin(meses)]
             .groupby("airbnb_listing_id")[["d1", "dias_reservados", "apareceram"]]
             .sum(min_count=1))
        return s

    tot = soma(MESES).rename(columns=lambda c: c + "_total")
    fa = soma(MESES_FEVABR).rename(columns=lambda c: c + "_fa")

    lp = dims.merge(dia_periodo, on="airbnb_listing_id", how="left")
    lp = lp.merge(tot, on="airbnb_listing_id", how="left").merge(fa, on="airbnb_listing_id", how="left")

    def ocup(res, apa, d1):
        okd = d1 >= MIN_D1
        inf = np.where(okd, res / d1, np.nan)
        liq = np.where(okd, (res - apa) / d1, np.nan)
        return inf, liq

    lp["ocupacao_inferida_fevabr"], lp["ocupacao_liquida_fevabr"] = ocup(
        lp["dias_reservados_fa"], lp["apareceram_fa"], lp["d1_fa"]
    )
    lp["ocupacao_inferida_periodo"], lp["ocupacao_liquida_periodo"] = ocup(
        lp["dias_reservados_total"], lp["apareceram_total"], lp["d1_total"]
    )
    lp["tem_inferencia"] = (lp["d1_fa"] >= MIN_D1).fillna(False)
    lp = lp.rename(columns={"d1_total": "d1_total", "d1_fa": "d1_fevabr",
                            "dias_reservados_total": "dias_reservados_total",
                            "dias_reservados_fa": "dias_reservados_fevabr",
                            "apareceram_total": "apareceram_total",
                            "apareceram_fa": "apareceram_fevabr"})
    return lp


# --------------------------------------------------------------------------- #
def agregar_celula(lm: pd.DataFrame, chaves: list[str], parcial_from_mes: bool) -> pd.DataFrame:
    base = lm.groupby(chaves).agg(
        n_listings=("airbnb_listing_id", "nunique"),
        diaria_mediana=("diaria_media", "median"),
        diaria_p25=("diaria_media", lambda s: s.quantile(0.25)),
        diaria_p75=("diaria_media", lambda s: s.quantile(0.75)),
    )
    inf = lm[lm["tem_inferencia"]].groupby(chaves).agg(
        n_com_inferencia=("airbnb_listing_id", "nunique"),
        ocupacao_mediana=("ocupacao_inferida", "median"),
        ocupacao_liquida_mediana=("ocupacao_liquida", "median"),
        dias_reservados_mediana=("dias_reservados", "median"),
        dias_reservados_total=("dias_reservados", "sum"),
    )
    out = base.join(inf)
    out["n_com_inferencia"] = out["n_com_inferencia"].fillna(0).astype(int)
    out["dias_reservados_total"] = out["dias_reservados_total"].fillna(0).astype(int)
    out["amostra_pequena"] = out["n_com_inferencia"] < MIN_AMOSTRA
    out = out.reset_index()
    if parcial_from_mes:
        out["cobertura_parcial"] = out["mes"].eq("2025-01")
    return out


def agregar_periodo(lp: pd.DataFrame, chaves: list[str]) -> pd.DataFrame:
    base = lp.groupby(chaves).agg(
        n_listings=("airbnb_listing_id", "nunique"),
        diaria_mediana_periodo=("diaria_media_periodo", "median"),
        diaria_p25=("diaria_media_periodo", lambda s: s.quantile(0.25)),
        diaria_p75=("diaria_media_periodo", lambda s: s.quantile(0.75)),
    )
    inf = lp[lp["tem_inferencia"]].groupby(chaves).agg(
        n_com_inferencia=("airbnb_listing_id", "nunique"),
        ocupacao_mediana_fevabr=("ocupacao_inferida_fevabr", "median"),
        ocupacao_liquida_mediana_fevabr=("ocupacao_liquida_fevabr", "median"),
        ocupacao_mediana_periodo=("ocupacao_inferida_periodo", "median"),
        dias_reservados_mediana=("dias_reservados_fevabr", "median"),
        dias_reservados_total=("dias_reservados_fevabr", "sum"),
    )
    out = base.join(inf)
    out["n_com_inferencia"] = out["n_com_inferencia"].fillna(0).astype(int)
    out["dias_reservados_total"] = out["dias_reservados_total"].fillna(0).astype(int)
    out["amostra_pequena"] = out["n_com_inferencia"] < MIN_AMOSTRA
    return out.reset_index()


# --------------------------------------------------------------------------- #
def main() -> None:
    b = carregar_interim()
    p, dims, orfaos, n_fora = preparar(b["price"], b["mesh"], b["details"])

    dia_lm, dia_periodo = diarias_por_listing_mes(p)
    inf = inferencia_por_listing_mes(p)
    lm = montar_listing_mes(dia_lm, inf, p)
    lp = montar_listing_periodo(lm, dia_periodo, p)

    bpm = agregar_celula(lm, ["suburb", "perfil", "mes"], parcial_from_mes=True)
    bpp = agregar_periodo(lp, ["suburb", "perfil"])
    pp = agregar_periodo(lp, ["perfil"])
    bp = agregar_periodo(lp, ["suburb"])

    DIR_PROC.mkdir(parents=True, exist_ok=True)
    saidas = {
        "metricas_listing_mes": lm,
        "metricas_listing_periodo": lp,
        "metricas_bairro_perfil_mes": bpm,
        "metricas_bairro_perfil_periodo": bpp,
        "metricas_perfil_periodo": pp,
        "metricas_bairro_periodo": bp,
    }
    for nome, df in saidas.items():
        df.to_parquet(DIR_PROC / f"{nome}.parquet", index=False)

    # ------------------------------------------------------------------ relatorio
    log("# Relatorio de metricas base — Etapa 2")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Fonte: data/interim/*.parquet. "
        f"Saida: data/processed/. Receita NAO montada aqui (Etapa 3)._")
    log()
    log("> ## AVISO IMPORTANTE — a ocupacao inferida e APENAS REFERENCIA")
    log("> ")
    log("> As metricas de ocupacao (`ocupacao_inferida`, `ocupacao_liquida`, `dias_reservados`) "
        "**nao sao a taxa de ocupacao real** dos imoveis. Elas capturam somente as reservas que "
        "**foram realizadas na janela de scraping, entre 06 e 20 de janeiro de 2025**, para datas "
        "que ja estavam publicadas no calendario em 06/jan.")
    log("> ")
    log("> A ocupacao efetiva de cada mes **pode ser bem diferente** (maior ou menor): reservas "
        "feitas antes de 06/jan ou depois de 20/jan nao aparecem, cancelamentos e novas aberturas "
        "de calendario distorcem o sinal, e meses mais distantes (mar/abr) sao subestimados porque "
        "quase nenhuma reserva para eles ocorre numa janela de 14 dias.")
    log("> ")
    log("> **Uso correto:** comparacao relativa entre perfis/bairros sob a mesma janela. "
        "**Uso incorreto:** ler estes numeros como a ocupacao anual ou mensal do imovel. A "
        "ocupacao para o calculo de retorno (Etapa 3+) vem de benchmarks de mercado, ancorados "
        "neste sinal apenas como piso comparativo.")
    log()
    log("## Avisos metodologicos")
    log()
    log("- **Janela de inferencia** = datas de estadia posteriores a ultima captura de cada "
        "listing (~ apos 2025-01-20).")
    log("- **Janeiro e parcial** (so 21-31/jan): celulas de jan tem `cobertura_parcial=True`. "
        "Metrica principal do periodo = **fev-abr**.")
    tot_res = int(lm["dias_reservados"].sum())
    tot_apa = int(lm["apareceram"].sum())
    log(f"- Entre a 1a e a ultima captura: **{tot_res} datas sumiram** (proxy de reserva) mas "
        f"**{tot_apa} apareceram** (calendario expandiu). Por isso `ocupacao_inferida` (so sumico) "
        f"e um piso ruidoso e ha tambem `ocupacao_liquida` (sumico - aparicao, pode ser negativa).")
    log(f"- **{len(orfaos)} listings** tem preco mas nao tem `suburb`/`perfil` -> excluidos das "
        f"metricas: {', '.join(orfaos)}")
    log(f"- Linhas de `price` com data fora de jan-abr/2025 descartadas: {n_fora}")
    log(f"- `ocupacao` do listing-mes so e calculada com **|D1| >= {MIN_D1}**; "
        f"`amostra_pequena` = `n_com_inferencia` < {MIN_AMOSTRA}.")
    log("- **A janela de observacao tem ~14 dias** (06/jan -> 20/jan). So da para detectar reservas "
        "feitas nesse intervalo, para datas que ja estavam no calendario em 06/jan. Quanto mais "
        "longe o mes, menor a fracao das reservas do mes que cai nessa janela -> `ocupacao_inferida` "
        "**subestima cada vez mais** de jan p/ abr. O gradiente jan>fev>mar>abr e majoritariamente "
        "artefato da janela, nao sazonalidade real.")
    log("- **`ocupacao_liquida` nao e interpretavel em mar/abr**: nesses meses o calendario de 06/jan "
        "tinha poucas datas (|D1| pequeno) e ate 20/jan muitas foram abertas (`apareceram` >> |D1|), "
        "entao `(sumiram - apareceram)/|D1|` fica fortemente negativo por expansao de calendario, nao "
        "por 'desocupacao'. Usar `ocupacao_liquida` no maximo em jan/fev.")
    log("- Recomendacao p/ Etapa 3: comparar perfis por **jan (parcial) + fev**, e preferir "
        "`dias_reservados` (contagem absoluta na mesma janela p/ todos) a taxas de ocupacao.")
    log()

    log("## Cobertura")
    log()
    cob = lm.groupby("mes").agg(
        listings_ativos=("airbnb_listing_id", "nunique"),
        com_inferencia=("tem_inferencia", "sum"),
    ).reset_index()
    log(md(cob))
    log()
    log(f"- Listings distintos com `tem_inferencia` (qualquer mes): "
        f"**{int(lm.loc[lm['tem_inferencia'], 'airbnb_listing_id'].nunique())}**")
    log(f"- Celulas `suburb x perfil x mes`: {len(bpm)} | com `amostra_pequena`: "
        f"{int(bpm['amostra_pequena'].sum())}")
    log(f"- Celulas `suburb x perfil` (periodo): {len(bpp)} | com `amostra_pequena`: "
        f"{int(bpp['amostra_pequena'].sum())}")
    log()

    log("## Distribuicao da ocupacao inferida por mes (listings com inferencia)")
    log()
    linhas = []
    for mes, g in lm[lm["tem_inferencia"]].groupby("mes"):
        linhas.append({
            "mes": mes,
            "cobertura_parcial": bool(g["cobertura_parcial"].iloc[0]),
            "n_listings_infer": int(g["airbnb_listing_id"].nunique()),
            "d1_mediano": round(g["d1"].median(), 1),
            "ocup_inferida_mediana": round(g["ocupacao_inferida"].median(), 3),
            "ocup_inferida_media": round(g["ocupacao_inferida"].mean(), 3),
            "ocup_liquida_mediana": round(g["ocupacao_liquida"].median(), 3),
            "%_com_reserva": round(100 * (g["dias_reservados"] > 0).mean(), 1),
            "dias_reservados_total": int(g["dias_reservados"].sum()),
            "apareceram_total": int(g["apareceram"].sum()),
        })
    log(md(pd.DataFrame(linhas)))
    log()

    log("## Bairro x perfil — periodo fev-abr (ordenado por dias reservados totais)")
    log()
    cols = ["suburb", "perfil", "n_listings", "n_com_inferencia", "diaria_mediana_periodo",
            "ocupacao_mediana_fevabr", "ocupacao_liquida_mediana_fevabr",
            "dias_reservados_mediana", "dias_reservados_total", "amostra_pequena"]
    tab = bpp[cols].sort_values("dias_reservados_total", ascending=False).round(3)
    log(md(tab))
    log()

    log("## Marginal por perfil (periodo fev-abr)")
    log()
    log(md(pp[["perfil", "n_listings", "n_com_inferencia", "diaria_mediana_periodo",
              "ocupacao_mediana_fevabr", "ocupacao_liquida_mediana_fevabr",
              "dias_reservados_mediana", "dias_reservados_total"]]
          .sort_values("dias_reservados_total", ascending=False).round(3)))
    log()
    log("## Marginal por bairro (periodo fev-abr)")
    log()
    log(md(bp[["suburb", "n_listings", "n_com_inferencia", "diaria_mediana_periodo",
              "ocupacao_mediana_fevabr", "ocupacao_liquida_mediana_fevabr",
              "dias_reservados_mediana", "dias_reservados_total"]]
          .sort_values("dias_reservados_total", ascending=False).round(3)))
    log()

    log("## Previa orientativa — NAO OFICIAL (receita so na Etapa 3)")
    log()
    log("_Ordena celulas por `dias_reservados_total x diaria_mediana` so para leitura do "
        "checkpoint. Nao vai para nenhum parquet._")
    prev = bpp[bpp["n_com_inferencia"] >= MIN_AMOSTRA].copy()
    prev["proxy_receita_total"] = (prev["dias_reservados_total"] * prev["diaria_mediana_periodo"]).round(0)
    prev = prev.sort_values("proxy_receita_total", ascending=False)
    log(md(prev[["suburb", "perfil", "n_com_inferencia", "diaria_mediana_periodo",
                 "dias_reservados_total", "proxy_receita_total"]].head(15)))
    log()

    log("## Conferencia manual (1 listing com 3 capturas)")
    log()
    cand = (lm[(lm["n_capturas"] == 3) & lm["tem_inferencia"] & (lm["dias_reservados"] > 0)]
            .groupby("airbnb_listing_id")["dias_reservados"].sum().sort_values(ascending=False))
    exemplo = cand.index[0]
    ex = lm[lm["airbnb_listing_id"] == exemplo][
        ["mes", "n_datas_disp", "diaria_media", "d1", "d3", "dias_reservados", "apareceram",
         "ocupacao_inferida", "ocupacao_liquida", "tem_inferencia"]
    ].round(3)
    log(f"`airbnb_listing_id = {exemplo}` | suburb "
        f"{lm.loc[lm['airbnb_listing_id'] == exemplo, 'suburb'].iloc[0]} | perfil "
        f"{lm.loc[lm['airbnb_listing_id'] == exemplo, 'perfil'].iloc[0]}")
    log()
    log(md(ex))
    log()

    log("## Arquivos gravados")
    for nome, df in saidas.items():
        log(f"- data/processed/{nome}.parquet  ({df.shape[0]} linhas x {df.shape[1]} colunas)")

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
