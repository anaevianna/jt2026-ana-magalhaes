"""Etapa 3 -- Anualizacao (projecao de receita bruta 12 meses).

Le as tabelas da Etapa 2 (data/processed/metricas_*), aplica premissas sazonais
de mercado e projeta receita anual por `suburb x perfil` (e marginais por perfil
e por bairro), em 3 cenarios de ocupacao. Escreve tabelas em data/processed/ e
`outputs/reports/anualizacao.md`.

Metodo (aprovado no checkpoint da Etapa 2)
-----------------------------------------
- OCUPACAO = mercado + fator relativo. O nivel vem de `PREMISSAS_OCUPACAO`
  (benchmarks por banda sazonal). Os dados observados jan+fev entram SO como
  `fator_demanda` (multiplicador ~0,6-1,4 por celula). Nunca definem o nivel.
- DIARIA = base observada + indice sazonal. `diaria_base` por celula = mediana
  observada de janeiro (fallback fev reescalada, depois periodo dessazonalizado);
  `INDICE_PRECO` calibrado nos dados jan-abr e extrapolado p/ mai-dez.
- Sem fallback p/ celula pequena: toda celula e projetada com qualquer n; cada
  linha carrega n e `confianca`. Celula sem sinal de demanda -> fator = 1,0.
- `cleaning_fee` fica fora (repasse) -> tratado na Etapa 4.

>>> A ocupacao inferida da Etapa 2 e APENAS REFERENCIA COMPARATIVA (reservas
    feitas entre 06 e 20/jan/2025). A ocupacao real pode ser bem diferente. <<<
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parent.parent
DIR_PROC = RAIZ / "data" / "processed"
REL = RAIZ / "outputs" / "reports" / "anualizacao.md"

# --- Premissas sazonais (documentadas; ver relatorio p/ fontes) ------------- #
BANDAS = {1: "alta", 2: "alta", 3: "ombro", 4: "baixa", 5: "baixa", 6: "baixa",
          7: "baixa", 8: "baixa", 9: "baixa", 10: "baixa", 11: "ombro", 12: "alta"}

PREMISSAS_OCUPACAO = {  # fracao de ocupacao de mercado por banda x cenario
    "alta":  {"conserv": 0.70, "base": 0.80, "otim": 0.90},
    "ombro": {"conserv": 0.50, "base": 0.55, "otim": 0.62},
    "baixa": {"conserv": 0.40, "base": 0.45, "otim": 0.50},
}

INDICE_PRECO = {  # diaria relativa a janeiro (=1,00); jan-abr observado, resto extrapolado
    1: 1.00, 2: 0.94, 3: 0.82, 4: 0.69, 5: 0.62, 6: 0.58,
    7: 0.66, 8: 0.58, 9: 0.60, 10: 0.66, 11: 0.80, 12: 1.00,
}

DIAS_MES = {1: 31, 2: 28, 3: 31, 4: 30, 5: 31, 6: 30,
            7: 31, 8: 31, 9: 30, 10: 31, 11: 30, 12: 31}

MES_NOME = {1: "jan", 2: "fev", 3: "mar", 4: "abr", 5: "mai", 6: "jun",
            7: "jul", 8: "ago", 9: "set", 10: "out", 11: "nov", 12: "dez"}

CENARIOS = ["conserv", "base", "otim"]
CLIP_FATOR = (0.6, 1.4)
CLIP_OCUP = (0.10, 0.97)
MIN_N_CONFIAVEL = 10  # n_com_inferencia p/ entrar na MEDIANA_GLOBAL e p/ confianca "media"

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    print(txt)


def md(df: pd.DataFrame) -> str:
    return "_(vazio)_" if df.empty else df.to_markdown(index=False)


def rotulo_confianca(n: int) -> str:
    return "alta" if n >= 30 else ("media" if n >= MIN_N_CONFIAVEL else "baixa")


# --------------------------------------------------------------------------- #
def calc_diaria_base(lm: pd.DataFrame, chaves: list[str]) -> pd.DataFrame:
    """diaria_base (nivel janeiro) por grupo: jan -> fev/0,94 -> periodo dessazonalizado."""
    lm = lm.copy()
    lm["ind"] = lm["mes_num"].map(INDICE_PRECO)
    lm["base_row"] = lm["diaria_media"] / lm["ind"]  # cada listing-mes reescalado p/ jan

    jan = lm[lm["mes_num"] == 1].groupby(chaves)["diaria_media"].median()
    fev = lm[lm["mes_num"] == 2].groupby(chaves)["diaria_media"].median() / INDICE_PRECO[2]
    dessaz = lm.groupby(chaves)["base_row"].median()

    idx = dessaz.index
    base = jan.reindex(idx)
    fonte = pd.Series(np.where(base.notna(), "janeiro", ""), index=idx)
    usa_fev = base.isna() & fev.reindex(idx).notna()
    base = base.fillna(fev.reindex(idx))
    fonte = fonte.mask(usa_fev, "fevereiro_reescalada")
    usa_des = base.isna()
    base = base.fillna(dessaz)
    fonte = fonte.mask(usa_des, "periodo_dessaz")

    return pd.DataFrame({"diaria_base": base, "fonte_diaria_base": fonte})


def calc_fator_demanda(lm_jf: pd.DataFrame, chaves: list[str], mediana_global: float) -> pd.DataFrame:
    """fator_demanda = clip(media(dias_reservados jan+fev) / MEDIANA_GLOBAL, 0,6, 1,4)."""
    g = lm_jf.groupby(chaves)
    demanda = g["dias_reservados"].mean().rename("demanda_bruta")
    n_infer = g["airbnb_listing_id"].nunique().rename("n_com_inferencia")
    out = pd.concat([demanda, n_infer], axis=1)
    out["sem_sinal_demanda"] = False
    out["fator_demanda"] = (out["demanda_bruta"] / mediana_global).clip(*CLIP_FATOR)
    return out


def montar_grupos(lm: pd.DataFrame, lm_jf: pd.DataFrame, chaves: list[str],
                  mediana_global: float) -> pd.DataFrame:
    n_listings = lm.groupby(chaves)["airbnb_listing_id"].nunique().rename("n_listings")
    diaria = calc_diaria_base(lm, chaves)
    fator = calc_fator_demanda(lm_jf, chaves, mediana_global)

    g = pd.DataFrame(index=n_listings.index).join(n_listings).join(diaria).join(fator)
    # celulas sem nenhum listing com inferencia jan+fev
    g["sem_sinal_demanda"] = g["fator_demanda"].isna()
    g["fator_demanda"] = g["fator_demanda"].fillna(1.0)
    g["n_com_inferencia"] = g["n_com_inferencia"].fillna(0).astype(int)
    g["demanda_bruta"] = g["demanda_bruta"]
    g["confianca"] = g["n_com_inferencia"].map(rotulo_confianca)
    return g.reset_index()


def projetar(grupos: pd.DataFrame, chaves: list[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aplica a projecao 12 meses x 3 cenarios. Retorna (wide_anual, long_mensal_base)."""
    linhas = []
    for _, row in grupos.iterrows():
        chave = {k: row[k] for k in chaves}
        for m in range(1, 13):
            diaria = row["diaria_base"] * INDICE_PRECO[m]
            reg_base = None
            for c in CENARIOS:
                ocup = float(np.clip(PREMISSAS_OCUPACAO[BANDAS[m]][c] * row["fator_demanda"], *CLIP_OCUP))
                rec = diaria * ocup * DIAS_MES[m]
                linhas.append({**chave, "mes_num": m, "cenario": c,
                               "diaria": diaria, "ocupacao": ocup, "receita_mensal": rec})
    proj = pd.DataFrame(linhas)

    anual = (proj.groupby(chaves + ["cenario"])["receita_mensal"].sum()
                 .unstack("cenario").add_prefix("receita_anual_"))
    base_m = proj[proj["cenario"] == "base"]
    piv = base_m.pivot_table(index=chaves, columns="mes_num", values="receita_mensal")
    anual["share_alta"] = (piv[[12, 1, 2]].sum(axis=1) / piv.sum(axis=1))
    anual["share_4meses"] = (piv[[12, 1, 2, 3]].sum(axis=1) / piv.sum(axis=1))
    anual["receita_mensal_media_base"] = anual["receita_anual_base"] / 12

    wide = grupos.merge(anual.reset_index(), on=chaves, how="left")

    long_base = base_m[chaves + ["mes_num", "diaria", "ocupacao", "receita_mensal"]].copy()
    long_base["mes"] = long_base["mes_num"].map(MES_NOME)
    return wide, long_base


# --------------------------------------------------------------------------- #
def main() -> None:
    lm = pd.read_parquet(DIR_PROC / "metricas_listing_mes.parquet")
    lm["mes_num"] = lm["mes"].str.slice(5, 7).astype(int)
    lm_jf = lm[lm["mes_num"].isin([1, 2]) & lm["tem_inferencia"]].copy()

    # MEDIANA_GLOBAL: mediana da demanda_bruta entre celulas com n_com_inferencia >= 10
    dem_cel = lm_jf.groupby(["suburb", "perfil"]).agg(
        demanda=("dias_reservados", "mean"),
        n=("airbnb_listing_id", "nunique"),
    )
    mediana_global = float(dem_cel.loc[dem_cel["n"] >= MIN_N_CONFIAVEL, "demanda"].median())

    g_cel = montar_grupos(lm, lm_jf, ["suburb", "perfil"], mediana_global)
    g_perf = montar_grupos(lm, lm_jf, ["perfil"], mediana_global)
    g_bai = montar_grupos(lm, lm_jf, ["suburb"], mediana_global)

    cel_wide, cel_long = projetar(g_cel, ["suburb", "perfil"])
    perf_wide, _ = projetar(g_perf, ["perfil"])
    bai_wide, _ = projetar(g_bai, ["suburb"])

    premissas = pd.DataFrame({
        "mes_num": list(range(1, 13)),
        "mes": [MES_NOME[m] for m in range(1, 13)],
        "banda": [BANDAS[m] for m in range(1, 13)],
        "dias_no_mes": [DIAS_MES[m] for m in range(1, 13)],
        "indice_preco": [INDICE_PRECO[m] for m in range(1, 13)],
        "ocup_conserv": [PREMISSAS_OCUPACAO[BANDAS[m]]["conserv"] for m in range(1, 13)],
        "ocup_base": [PREMISSAS_OCUPACAO[BANDAS[m]]["base"] for m in range(1, 13)],
        "ocup_otim": [PREMISSAS_OCUPACAO[BANDAS[m]]["otim"] for m in range(1, 13)],
    })

    DIR_PROC.mkdir(parents=True, exist_ok=True)
    saidas = {
        "premissas_sazonais": premissas,
        "anualizacao_bairro_perfil": cel_wide,
        "anualizacao_mensal": cel_long,
        "anualizacao_perfil": perf_wide,
        "anualizacao_bairro": bai_wide,
    }
    for nome, df in saidas.items():
        df.to_parquet(DIR_PROC / f"{nome}.parquet", index=False)

    # ------------------------------------------------------------------ relatorio
    log("# Relatorio de anualizacao — Etapa 3")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Fonte: data/processed/metricas_* (Etapa 2). "
        f"Saida: data/processed/anualizacao_*._")
    log()
    log("> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA")
    log("> ")
    log("> A projecao **nao** usa a ocupacao observada como nivel. O nivel de ocupacao vem de "
        "benchmarks de mercado (`PREMISSAS_OCUPACAO`). Os dados de 06-20/jan/2025 entram so como "
        "`fator_demanda` relativo entre perfis/bairros. A ocupacao real pode diferir bastante das "
        "premissas; por isso ha 3 cenarios.")
    log()

    log("## Premissas sazonais")
    log()
    log("**Bandas:** alta = dez, jan, fev · ombro = mar, nov · baixa = abr–out.")
    log()
    log(md(premissas))
    log()
    log("**Fontes das premissas de ocupacao:** ABIH-SC (~72% de media hoteleira, picos de 95%; "
        "~45% na baixa mai–ago), dados de aluguel por temporada em Itapema/Floripa (92–97% no pico), "
        "Secretaria de Turismo de Itapema. **Indice de preco:** jan–abr = mediana observada nos "
        f"dados (fev {INDICE_PRECO[2]:.2f} · mar {INDICE_PRECO[3]:.2f} · abr {INDICE_PRECO[4]:.2f} "
        f"vs jan); mai–dez extrapolado com piso de baixa ~{min(INDICE_PRECO.values()):.2f} "
        "(~42% de desconto vs janeiro) e leve alta em julho (ferias de inverno).")
    log()

    log("## Fator de demanda")
    log()
    log(f"`fator_demanda = clip( media(dias_reservados jan+fev da celula) / MEDIANA_GLOBAL, "
        f"{CLIP_FATOR[0]}, {CLIP_FATOR[1]} )`, com **MEDIANA_GLOBAL = {mediana_global:.2f}** "
        f"(mediana da demanda entre celulas com n_com_inferencia >= {MIN_N_CONFIAVEL}). "
        f"Celula sem nenhum listing com inferencia jan+fev -> `fator_demanda = 1,0` "
        f"e `sem_sinal_demanda = True`. Ocupacao mensal e depois limitada a "
        f"[{CLIP_OCUP[0]:.2f}, {CLIP_OCUP[1]:.2f}].")
    log()

    tab = cel_wide.copy()
    tab["receita_anual_base_(n)"] = tab.apply(
        lambda r: f"{r['receita_anual_base']:,.0f} (n={r['n_listings']}, "
                  f"conf={r['confianca']}{', sem sinal' if r['sem_sinal_demanda'] else ''})", axis=1)
    tab["faixa_conserv_otim"] = tab.apply(
        lambda r: f"{r['receita_anual_conserv']:,.0f} – {r['receita_anual_otim']:,.0f}", axis=1)
    cols = ["suburb", "perfil", "n_listings", "n_com_inferencia", "confianca", "diaria_base",
            "fonte_diaria_base", "fator_demanda", "receita_anual_base_(n)", "faixa_conserv_otim",
            "share_4meses"]
    tab = tab.sort_values("receita_anual_base", ascending=False)

    log(f"## Receita anual projetada — celulas CONFIAVEIS (n_com_inferencia >= {MIN_N_CONFIAVEL})")
    log()
    log("_Estas sao as combinacoes com amostra suficiente para o fator de demanda. "
        "Receita **bruta** de diarias (sem custos, sem cleaning_fee). O ROI/payback vem na Etapa 4._")
    log()
    log(md(tab[tab["n_com_inferencia"] >= MIN_N_CONFIAVEL][cols].round(3)))
    log()
    log("## Demais celulas (n_com_inferencia < 10) — INDICATIVO, nao conclusivo")
    log()
    log("_Amostra pequena: a diaria vem de poucos listings e o fator de demanda e fraco ou "
        "ausente (`sem sinal` = fator 1,0). Ler so como ordem de grandeza._")
    log()
    log(md(tab[tab["n_com_inferencia"] < MIN_N_CONFIAVEL][cols].round(3)))
    log()

    log("## Marginal por perfil (cenario base)")
    log()
    log(md(perf_wide.sort_values("receita_anual_base", ascending=False)[
        ["perfil", "n_listings", "n_com_inferencia", "confianca", "diaria_base", "fator_demanda",
         "receita_anual_conserv", "receita_anual_base", "receita_anual_otim", "share_4meses"]
    ].round(3)))
    log()
    log("## Marginal por bairro (cenario base)")
    log()
    log(md(bai_wide.sort_values("receita_anual_base", ascending=False)[
        ["suburb", "n_listings", "n_com_inferencia", "confianca", "diaria_base", "fator_demanda",
         "receita_anual_conserv", "receita_anual_base", "receita_anual_otim", "share_4meses"]
    ].round(3)))
    log()

    log("## Curva mensal (cenario base) — 4 celulas confiaveis com maior receita anual")
    log()
    top4 = (cel_wide[cel_wide["n_com_inferencia"] >= MIN_N_CONFIAVEL]
            .sort_values("receita_anual_base", ascending=False).head(4)[["suburb", "perfil"]])
    for _, r in top4.iterrows():
        sub = cel_long[(cel_long["suburb"] == r["suburb"]) & (cel_long["perfil"] == r["perfil"])]
        sub = sub.sort_values("mes_num")[["mes", "diaria", "ocupacao", "receita_mensal"]]
        log(f"**{r['suburb']} · {r['perfil']}**")
        log(md(sub.round(2)))
        log()

    log("## Cross-checks")
    log()
    grandes = cel_wide[cel_wide["n_com_inferencia"] >= MIN_N_CONFIAVEL]
    log(f"- `share_4meses` (dez+jan+fev+mar / anual) nas {len(grandes)} celulas com "
        f"n_com_inferencia >= {MIN_N_CONFIAVEL}: min {grandes['share_4meses'].min():.2f} · "
        f"mediana {grandes['share_4meses'].median():.2f} · max {grandes['share_4meses'].max():.2f}. "
        f"Benchmark informal (Florianopolis): ~0,70 da receita em ~4 meses. Alerta se fora de "
        f"~0,45–0,75.")
    fora = grandes[(grandes["share_4meses"] < 0.45) | (grandes["share_4meses"] > 0.75)]
    log(f"- Celulas grandes fora da faixa: {len(fora)}"
        + ("" if fora.empty else " -> " + ", ".join(f"{a} {b}" for a, b in
           zip(fora['suburb'], fora['perfil']))))
    log(f"- Como `fator_demanda` e `INDICE_PRECO` sao iguais entre cenarios, `share_4meses` "
        f"independe do cenario (so a ocupacao de nivel muda).")
    log()

    log("## Conferencia manual")
    log()
    r = (cel_wide[cel_wide["n_com_inferencia"] >= MIN_N_CONFIAVEL]
         .sort_values("receita_anual_base", ascending=False).iloc[0])
    for m in (1, 7):
        diaria = r["diaria_base"] * INDICE_PRECO[m]
        ocup = float(np.clip(PREMISSAS_OCUPACAO[BANDAS[m]]["base"] * r["fator_demanda"], *CLIP_OCUP))
        rec = diaria * ocup * DIAS_MES[m]
        log(f"- {r['suburb']} · {r['perfil']} · mes {MES_NOME[m]}: "
            f"diaria = {r['diaria_base']:.2f} x {INDICE_PRECO[m]:.2f} = {diaria:.2f}; "
            f"ocup = clip({PREMISSAS_OCUPACAO[BANDAS[m]]['base']:.2f} x {r['fator_demanda']:.3f}) "
            f"= {ocup:.3f}; receita = {diaria:.2f} x {ocup:.3f} x {DIAS_MES[m]} = **{rec:,.0f}**")
    log()

    log("## Arquivos gravados")
    for nome, df in saidas.items():
        log(f"- data/processed/{nome}.parquet  ({df.shape[0]} linhas x {df.shape[1]} colunas)")

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
