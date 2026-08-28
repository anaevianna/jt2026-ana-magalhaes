"""Etapa 5 -- Analise de caracteristicas (Pergunta 3).

Compara os atributos dos listings TOP vs BOTTOM performers e roda uma regressao
para ver o que mais pesa na demanda observada. Le
`data/processed/metricas_listing_mes.parquet` + `data/interim/{details,hosts}.parquet`.
Escreve tabelas em `data/processed/` + `outputs/reports/caracteristicas.md`.

Decisoes (checkpoint da Etapa 4)
-------------------------------
- Performance = `proxy_receita_jf = dias_reservados(jan+fev) x diaria_media(jan+fev)`,
  so nos 612 listings com `tem_inferencia` em jan ou fev.
- Grupos ESTRATIFICADOS por perfil (casa* -> um estrato so). `bottom` = todos do
  estrato com `dias_reservados_jf == 0`; `top` = top 20% por proxy (proxy > 0);
  `meio` = resto. Tamanhos assimetricos, reportados.
- Regressao unica com tudo junto; ratings/reviews/`sem_avaliacao` marcados como
  possivelmente endogenos (causalidade reversa).

>>> A ocupacao inferida da Etapa 2 e APENAS REFERENCIA COMPARATIVA (reservas
    feitas entre 06 e 20/jan/2025). A taxa real pode ser bem diferente. <<<
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from bases import carregar_interim
import ast

from comum import chave_norm, contar_lista_json

RAIZ = Path(__file__).resolve().parent.parent
DIR_PROC = RAIZ / "data" / "processed"
REL = RAIZ / "outputs" / "reports" / "caracteristicas.md"

ATTR_BOOL = ["is_superhost", "can_instant_book", "is_guest_favorite",
             "is_professional", "is_new_listing", "sem_avaliacao"]
ATTR_NUM = ["picture_count", "n_amenidades", "number_of_reviews", "number_of_bathrooms",
            "number_of_beds", "number_of_guests", "cleaning_fee",
            "star_rating_host", "years_host", "months_host", "number_of_reviews_host"]
ATTR_RATING = ["star_rating", "guest_satisfaction_overall", "location_rating", "value_rating",
               "cleanliness_rating", "accuracy_rating", "checkin_rating", "communication_rating"]

# Baldes canonicos de amenidades -> substrings (aplicadas sobre o texto normalizado
# de cada item da lista `amenities`, sem acento e minusculo).
MAPA_AMENIDADES: dict[str, list[str]] = {
    "wifi": ["wi-fi", "wifi", "ethernet"],
    "ar_condicionado": ["ar-condicionado", "ar condicionado"],
    "aquecimento": ["aquecimento", "aquecedor"],
    "cozinha": ["cozinha"],
    "microondas": ["microondas"],
    "forno": ["forno"],
    "fogao": ["fogao"],
    "geladeira": ["refrigerador", "geladeira"],
    "freezer": ["freezer"],
    "frigobar": ["frigobar", "minibar"],
    "cafeteira": ["cafeteira"],
    "loucas_utensilios": ["loucas e talheres", "itens basicos de cozinha", "utensilios"],
    "maquina_lavar": ["maquina de lavar"],
    "secadora": ["secadora"],
    "ferro_passar": ["ferro de passar"],
    "secador_cabelo": ["secador de cabelo"],
    "roupa_cama_extra": ["roupa de cama", "cobertores e travesseiros"],
    "tv": ["tv", "televis"],
    "espaco_trabalho": ["espaco de trabalho", "trabalho exclusivo"],
    "self_checkin": ["self check-in", "fechadura inteligente"],
    "entrada_privada": ["entrada privada", "entrada independente"],
    "elevador": ["elevador"],
    "estacionamento": ["estacionamento", "garagem", "vaga"],
    "piscina": ["piscina"],
    "churrasqueira": ["churrasqueira", "utensilios para churrasco", "area de jantar externa"],
    "academia": ["academia", "fitness"],
    "sauna": ["sauna"],
    "sala_jogos": ["mesa de bilhar", "jogos de tabuleiro", "pista de boliche", "sinuca",
                   "pebolim", "mesa de pingue"],
    "vista_mar": ["vista para a praia", "vista para o mar", "vista para as aguas",
                  "vista para o oceano", "vista para o horizonte"],
    "acesso_praia": ["acesso a praia", "itens basicos de praia", "beira-mar"],
    "varanda_patio": ["varanda", "patio", "sacada", "moveis externos"],
    "pet_friendly": ["permitido animais"],
    "cameras_seguranca": ["cameras de seguranca"],
    "detector_fumaca": ["detector de fumaca", "alarme de fumaca"],
    "extintor": ["extintor"],
    "familia_bebe": ["berco", "cadeira alta", "livros e brinquedos", "portao para bebe"],
    "estadia_longa": ["estadias de longa duracao"],
}

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    try:
        print(txt)
    except UnicodeEncodeError:
        print(txt.encode("ascii", "replace").decode())


def md(df: pd.DataFrame) -> str:
    return "_(vazio)_" if df.empty else df.to_markdown(index=False)


def num(s: pd.Series) -> pd.Series:
    if str(s.dtype) == "boolean":
        return s.astype("float")
    return pd.to_numeric(s, errors="coerce")


# --------------------------------------------------------------------------- #
def base_performance() -> pd.DataFrame:
    lm = pd.read_parquet(DIR_PROC / "metricas_listing_mes.parquet")
    lm["mn"] = lm["mes"].str.slice(5, 7).astype(int)
    jf = lm[lm["mn"].isin([1, 2]) & lm["tem_inferencia"]]
    perf = jf.groupby("airbnb_listing_id").agg(
        suburb=("suburb", "first"), perfil=("perfil", "first"),
        listing_type=("listing_type", "first"),
        dias_reservados_jf=("dias_reservados", "sum"),
        diaria_media_jf=("diaria_media", "mean"),
    ).reset_index()
    perf["proxy_receita_jf"] = perf["dias_reservados_jf"] * perf["diaria_media_jf"]
    perf["estrato"] = np.where(perf["perfil"].str.startswith("casa"),
                               "casa (todas)", perf["perfil"])

    partes = []
    for _, g in perf.groupby("estrato"):
        g = g.copy()
        k = int(np.ceil(len(g) * 0.2))
        top_ids = set(g[g["proxy_receita_jf"] > 0].nlargest(k, "proxy_receita_jf")["airbnb_listing_id"])
        g["grupo"] = np.where(g["airbnb_listing_id"].isin(top_ids), "top",
                     np.where(g["dias_reservados_jf"] == 0, "bottom", "meio"))
        partes.append(g)
    return pd.concat(partes, ignore_index=True)


def juntar_atributos(perf: pd.DataFrame) -> pd.DataFrame:
    b = carregar_interim()
    d = b["details"].copy()
    d["n_amenidades"] = d["amenities"].map(contar_lista_json)
    h = (b["hosts"].sort_values("host_snapshot_date")
         .drop_duplicates("owner_id", keep="last"))
    d = d.merge(h[["owner_id", "is_superhost", "star_rating_host", "years_host",
                   "months_host", "number_of_reviews_host"]], on="owner_id", how="left")
    cols = ["airbnb_listing_id", "amenities"] + ATTR_BOOL + ATTR_NUM + ATTR_RATING
    return perf.merge(d[cols], on="airbnb_listing_id", how="left")


def flags_amenidades(amenities_str: pd.Series) -> pd.DataFrame:
    """Uma coluna booleana por balde de MAPA_AMENIDADES, a partir do texto da lista."""
    def itens_norm(s):
        try:
            return [chave_norm(x) for x in ast.literal_eval(s)] if isinstance(s, str) else []
        except (ValueError, SyntaxError):
            return []
    listas = amenities_str.map(itens_norm)
    out = {}
    for balde, kws in MAPA_AMENIDADES.items():
        out[f"am_{balde}"] = listas.map(
            lambda itens: any(any(k in it for k in kws) for it in itens))
    return pd.DataFrame(out, index=amenities_str.index)


def analise_amenidades(df: pd.DataFrame) -> pd.DataFrame:
    """% de listings com cada balde de amenidade em top vs bottom + Fisher + Spearman com o proxy."""
    fl = flags_amenidades(df["amenities"])
    dfa = pd.concat([df[["grupo", "proxy_receita_jf"]].reset_index(drop=True),
                     fl.reset_index(drop=True)], axis=1)
    top = dfa[dfa["grupo"] == "top"]
    bot = dfa[dfa["grupo"] == "bottom"]
    linhas = []
    for col in fl.columns:
        balde = col[3:]
        t, bt = top[col].astype(bool), bot[col].astype(bool)
        a, b_ = int(t.sum()), int((~t).sum())
        c, d_ = int(bt.sum()), int((~bt).sum())
        p = stats.fisher_exact([[a, b_], [c, d_]])[1]
        rho, prho = stats.spearmanr(dfa[col].astype(float), dfa["proxy_receita_jf"])
        pct_t, pct_b = t.mean() * 100, bt.mean() * 100
        linhas.append(dict(
            amenidade=balde, prevalencia_pct=round(dfa[col].mean() * 100, 1),
            pct_top=round(pct_t, 1), pct_bottom=round(pct_b, 1),
            dif_pp=round(pct_t - pct_b, 1),
            razao=round(pct_t / pct_b, 2) if pct_b else np.nan,
            fisher_p=round(p, 3), significativo=bool(p < 0.05),
            spearman_rho=round(rho, 3), spearman_p=round(prho, 3),
        ))
    return pd.DataFrame(linhas).sort_values("dif_pp", ascending=False), \
        pd.concat([df[["airbnb_listing_id"]].reset_index(drop=True), fl.reset_index(drop=True)], axis=1)


# --------------------------------------------------------------------------- #
def comparar_top_bottom(df: pd.DataFrame) -> pd.DataFrame:
    top = df[df["grupo"] == "top"]
    bot = df[df["grupo"] == "bottom"]
    linhas = []
    for c in ATTR_BOOL:
        t = num(top[c]).dropna()
        bt = num(bot[c]).dropna()
        a, b_ = int(t.sum()), int(len(t) - t.sum())
        cc, dd = int(bt.sum()), int(len(bt) - bt.sum())
        p = stats.fisher_exact([[a, b_], [cc, dd]])[1] if min(len(t), len(bt)) else np.nan
        linhas.append(dict(atributo=c, tipo="bool", top_n=len(t), bottom_n=len(bt),
                           top_valor=t.mean(), top_mediana=np.nan,
                           bottom_valor=bt.mean(), bottom_mediana=np.nan,
                           diferenca=t.mean() - bt.mean(),
                           dif_pct=(t.mean() / bt.mean() - 1) * 100 if bt.mean() else np.nan,
                           teste="fisher", p_valor=p,
                           significativo=bool(pd.notna(p) and p < 0.05)))
    for c in ATTR_NUM + ATTR_RATING:
        t = num(top[c])
        bt = num(bot[c])
        if c in ATTR_RATING:
            t, bt = t[t > 0], bt[bt > 0]
        else:
            t, bt = t.dropna(), bt.dropna()
        if len(t) >= 3 and len(bt) >= 3:
            p = stats.mannwhitneyu(t, bt, alternative="two-sided")[1]
        else:
            p = np.nan
        linhas.append(dict(atributo=c, tipo="num", top_n=len(t), bottom_n=len(bt),
                           top_valor=t.mean(), top_mediana=t.median(),
                           bottom_valor=bt.mean(), bottom_mediana=bt.median(),
                           diferenca=t.mean() - bt.mean(),
                           dif_pct=(t.mean() / bt.mean() - 1) * 100 if bt.mean() else np.nan,
                           teste="mannwhitney", p_valor=p,
                           significativo=bool(pd.notna(p) and p < 0.05)))
    return pd.DataFrame(linhas)


def correlacoes(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for c in ATTR_NUM + ATTR_RATING + ATTR_BOOL:
        x = num(df[c])
        y = df["proxy_receita_jf"]
        m = x.notna()
        if c in ATTR_RATING:
            m = m & (x > 0)
        if m.sum() < 10:
            continue
        rho, p = stats.spearmanr(x[m], y[m])
        linhas.append(dict(variavel=c, spearman_rho=rho, p_valor=p, n=int(m.sum())))
    out = pd.DataFrame(linhas)
    return out.reindex(out["spearman_rho"].abs().sort_values(ascending=False).index)


def regressao(df: pd.DataFrame) -> tuple[pd.DataFrame, float, int]:
    reg = df.copy()
    reg["y"] = np.log1p(reg["proxy_receita_jf"])

    gs = num(reg["guest_satisfaction_overall"])
    reg["gsat"] = np.where(gs > 0, gs, gs[gs > 0].median())

    pred_num = ["picture_count", "n_amenidades", "number_of_reviews", "number_of_bathrooms",
                "number_of_beds", "number_of_guests", "cleaning_fee", "star_rating_host",
                "years_host", "number_of_reviews_host", "gsat"]
    termos = []
    for c in pred_num:
        x = num(reg[c])
        z = (x - x.mean()) / x.std(ddof=0)
        reg[c + "_z"] = z.fillna(0.0)
        termos.append(c + "_z")
    for c in ATTR_BOOL:
        reg[c + "_f"] = num(reg[c]).fillna(0.0)
        termos.append(c + "_f")

    formula = "y ~ " + " + ".join(termos) + " + C(perfil) + C(suburb)"
    m = smf.ols(formula, data=reg).fit()

    res = pd.DataFrame({
        "termo": m.params.index, "coef": m.params.values,
        "erro_padrao": m.bse.values, "t": m.tvalues.values, "p_valor": m.pvalues.values,
    })
    res["padronizado"] = res["termo"].str.endswith("_z")
    res["controle"] = res["termo"].str.startswith("C(")
    return res, float(m.rsquared), int(m.nobs)


# --------------------------------------------------------------------------- #
def main() -> None:
    perf = base_performance()
    df = juntar_atributos(perf)

    tb = comparar_top_bottom(df)
    corr = correlacoes(df)
    reg, r2, nobs = regressao(df)
    amen, amen_listing = analise_amenidades(df)

    DIR_PROC.mkdir(parents=True, exist_ok=True)
    saidas = {
        "performance_listing": df.drop(columns=["amenities"]),
        "caracteristicas_top_bottom": tb,
        "caracteristicas_correlacoes": corr,
        "caracteristicas_regressao": reg,
        "caracteristicas_amenidades": amen,
        "amenidades_listing": amen_listing,
    }
    for nome, s in saidas.items():
        s.to_parquet(DIR_PROC / f"{nome}.parquet", index=False)

    # ------------------------------------------------------------------ relatorio
    log("# Relatorio de caracteristicas — Etapa 5")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Fonte: metricas_listing_mes (Etapa 2) + "
        f"details/hosts (Etapa 1b). Saida: data/processed/{{performance_listing,"
        f"caracteristicas_*}}._")
    log()
    log("> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA")
    log("> ")
    log("> `proxy_receita_jf` usa `dias_reservados` de jan+fev, que so capta reservas feitas "
        "entre 06 e 20/jan/2025. E um sinal **relativo** de demanda, nao a receita real. Serve "
        "para ordenar listings entre si, nao para medir performance absoluta.")
    log()

    log("## Universo e grupos")
    log()
    log(f"- **{len(df)} listings** com `tem_inferencia` em jan ou fev.")
    log(f"- Performance = `proxy_receita_jf = dias_reservados(jan+fev) x diaria_media(jan+fev)`.")
    log(f"- Estratificado por perfil (`casa*` num estrato so). `bottom` = proxy 0; `top` = top 20% "
        f"por proxy dentro do estrato; `meio` = resto.")
    log()
    comp = df.groupby(["estrato", "grupo"]).size().unstack("grupo").fillna(0).astype(int)
    comp = comp.reindex(columns=["top", "meio", "bottom"], fill_value=0)
    comp["total"] = comp.sum(axis=1)
    log(md(comp.reset_index()))
    log()
    tot = df["grupo"].value_counts()
    log(f"- Totais: top **{tot.get('top', 0)}** · meio **{tot.get('meio', 0)}** · "
        f"bottom **{tot.get('bottom', 0)}**.")
    log()

    log("## Composicao dos grupos (confounding — ja mitigado pela estratificacao)")
    log()
    log("**top/bottom por perfil:**")
    log(md(pd.crosstab(df.loc[df.grupo.isin(["top", "bottom"]), "perfil"],
                       df.loc[df.grupo.isin(["top", "bottom"]), "grupo"]).reset_index()))
    log()
    log("**top/bottom por bairro:**")
    log(md(pd.crosstab(df.loc[df.grupo.isin(["top", "bottom"]), "suburb"],
                       df.loc[df.grupo.isin(["top", "bottom"]), "grupo"]).reset_index()))
    log()

    log("## Top vs bottom — atributos")
    log()
    log("_`bool` = fracao com True (Fisher). `num` = media (Mann-Whitney); mediana entre "
        "parenteses. Ratings filtrados > 0. ★ = p < 0,05._")
    log()
    tv = tb.copy()
    tv["top"] = tv.apply(lambda r: f"{r.top_valor:.2f}" + (
        f" ({r.top_mediana:.1f})" if pd.notna(r.top_mediana) else ""), axis=1)
    tv["bottom"] = tv.apply(lambda r: f"{r.bottom_valor:.2f}" + (
        f" ({r.bottom_mediana:.1f})" if pd.notna(r.bottom_mediana) else ""), axis=1)
    tv["dif_%"] = tv["dif_pct"].round(0)
    tv["p"] = tv["p_valor"].map(lambda p: f"{p:.3f}" if pd.notna(p) else "—")
    tv["sig"] = np.where(tv["significativo"], "★", "")
    log(md(tv[["atributo", "tipo", "top_n", "bottom_n", "top", "bottom", "dif_%", "p", "sig"]]))
    log()

    log("## Amenidades — top vs bottom")
    log()
    n_top = int((df.grupo == "top").sum())
    n_bot = int((df.grupo == "bottom").sum())
    log(f"_Baldes canonicos (agrupam variantes de texto). `pct_top`/`pct_bottom` = % dos listings "
        f"do grupo com a amenidade (top n={n_top}, bottom n={n_bot}). `dif_pp` = pontos "
        f"percentuais top − bottom. Fisher exato; ★ = p < 0,05. Ordenado por `dif_pp`._")
    log()
    av = amen.copy()
    av["★"] = np.where(av["significativo"], "★", "")
    log(md(av[["amenidade", "prevalencia_pct", "pct_top", "pct_bottom", "dif_pp", "razao",
               "fisher_p", "★", "spearman_rho"]]))
    log()
    destaque_top = av[(av["dif_pp"] >= 5)].head(8)
    destaque_bot = av[(av["dif_pp"] <= -5)].sort_values("dif_pp").head(8)
    log("**Se destacam no TOP** (mais comuns nos melhores, dif_pp ≥ +5): "
        + (", ".join(f"{r.amenidade} (+{r.dif_pp:.0f}pp{'★' if r.significativo else ''})"
                     for _, r in destaque_top.iterrows()) or "nenhuma"))
    log()
    log("**Mais comuns no BOTTOM** (dif_pp ≤ −5): "
        + (", ".join(f"{r.amenidade} ({r.dif_pp:.0f}pp{'★' if r.significativo else ''})"
                     for _, r in destaque_bot.iterrows()) or "nenhuma"))
    log()
    n_sig = int(av["significativo"].sum())
    log(f"_{n_sig} de {len(av)} baldes com p < 0,05 no teste top/bottom. Amenidade e texto "
        "auto-declarado e inconsistente; os baldes sao aproximados._")
    log()
    log("**Leitura:** o que separa top de bottom sao **amenidades de lazer de condominio** — "
        "`sala_jogos` (+21pp, 3,4x), `academia` (+15pp, 3,6x), `piscina` (+14pp, 2,5x), `sauna`, "
        "`elevador` — mais um bloco de itens de unidade bem-equipada (`secador_cabelo`, "
        "`cafeteira`, `roupa_cama_extra`, `forno`, `ferro_passar`) e de seguranca (`extintor`, "
        "`detector_fumaca`). Sao marcadores de **predio novo/grande + operacao profissional**, "
        "nao causas isoladas — andam junto com `n_amenidades` alto e `is_professional`. "
        "Itens 'de base' (wifi, ar-condicionado, TV, estacionamento, cozinha, maquina de lavar) "
        "estao em ~95-100% dos dois grupos e nao discriminam. **`vista_mar` e `acesso_praia` "
        "praticamente nao diferem** entre top e bottom.")
    log()

    log("## Correlacoes (Spearman) de cada variavel com `proxy_receita_jf` (n=612)")
    log()
    cv = corr.copy()
    cv["spearman_rho"] = cv["spearman_rho"].round(3)
    cv["p_valor"] = cv["p_valor"].map(lambda p: f"{p:.3f}")
    log(md(cv))
    log()

    log("## Regressao — `OLS( log1p(proxy_receita_jf) ~ atributos_z + bool + C(perfil) + C(suburb) )`")
    log()
    log(f"- **N = {nobs}** · **R² = {r2:.3f}**. Coeficientes `_z` = efeito de +1 desvio-padrao na "
        "variavel sobre `log1p(proxy)`; `_f` = efeito do booleano (0→1).")
    log("- **Ressalvas**: `star_rating`/`guest_satisfaction`/`number_of_reviews`/`sem_avaliacao` "
        "resultam de reservas passadas → possivel **causalidade reversa**. `number_of_reviews` e "
        "`sem_avaliacao` sao quase colineares (SE inflado). 40% de zeros em `proxy` → OLS em "
        "`log1p` e aproximacao.")
    log()
    rv = reg[~reg["controle"] & (reg["termo"] != "Intercept")].copy()
    rv = rv.reindex(rv["coef"].abs().sort_values(ascending=False).index)
    rv["coef"] = rv["coef"].round(3)
    rv["erro_padrao"] = rv["erro_padrao"].round(3)
    rv["p_valor"] = rv["p_valor"].map(lambda p: f"{p:.3f}")
    log(md(rv[["termo", "coef", "erro_padrao", "p_valor", "padronizado"]]))
    log()
    ctrl = reg[reg["controle"]].copy()
    ctrl["coef"] = ctrl["coef"].round(3)
    ctrl["p_valor"] = ctrl["p_valor"].map(lambda p: f"{p:.3f}")
    log("<details><summary>Controles C(perfil) / C(suburb)</summary>")
    log()
    log(md(ctrl[["termo", "coef", "p_valor"]]))
    log()
    log("</details>")
    log()

    log("## Interpretacao")
    log()
    log(f"- **Os atributos explicam pouco da demanda observada**: R² = {r2:.3f}. O que domina e o "
        "**perfil** (ex.: `apartamento 3q` tem coef +1,25, p=0,015) e o bairro (dummies grandes "
        "mas ruidosos, poucos significativos) — coerente com as etapas 3–4 serem no nivel "
        "`bairro x perfil`.")
    log("- **Sinais 'de qualidade' NAO separam top de bottom** dentro do perfil: `is_superhost` "
        "46% vs 44% (n.s.), `is_guest_favorite` ate MAIOR no bottom (64% vs 55%), e nenhuma nota "
        "de hospede (`star_rating`, `location_rating`, ...) e significativa.")
    log("- **O que aparece** (efeito pequeno): mais amenidades (`n_amenidades` +18%, coef z +0,60 "
        "p=0,001), gestao profissional (`is_professional` +57%), e host de alto volume "
        "(`number_of_reviews_host`: mediana 61 vs 40 — puxado por gestoras grandes tipo Seazone). "
        "`can_instant_book` correlaciona +0,10 mas nao passa no teste top/bottom.")
    log("- Diferencas com p baixo mas **magnitude irrelevante** (ratings ~4,8–4,9 nos dois grupos): "
        "significancia estatistica != relevancia pratica dado n grande.")
    log()

    log("## Achados-chave (top vs bottom, significativos)")
    log()
    sig = tb[tb["significativo"]].reindex(
        tb[tb["significativo"]]["dif_pct"].abs().sort_values(ascending=False).index)
    for _, r in sig.iterrows():
        direc = "MAIOR" if r["diferenca"] > 0 else "MENOR"
        if r["tipo"] == "bool":
            log(f"- **{r['atributo']}**: top {r['top_valor']*100:.0f}% vs bottom "
                f"{r['bottom_valor']*100:.0f}% (p={r['p_valor']:.3f}) — {direc} no top.")
        else:
            log(f"- **{r['atributo']}**: top {r['top_valor']:.1f} vs bottom {r['bottom_valor']:.1f} "
                f"({r['dif_pct']:+.0f}%, p={r['p_valor']:.3f}) — {direc} no top.")
    if sig.empty:
        log("- Nenhum atributo com p < 0,05.")
    log()

    log("## Conferencia")
    log()
    log(f"- Soma dos grupos = {df['grupo'].value_counts().sum()} (esperado {len(df)}).")
    log(f"- `bottom` com proxy > 0: {int((df.loc[df.grupo=='bottom','proxy_receita_jf']>0).sum())} "
        f"(esperado 0). `top` com proxy == 0: "
        f"{int((df.loc[df.grupo=='top','proxy_receita_jf']==0).sum())} (esperado 0).")
    sh = df.loc[df.grupo == "top", "is_superhost"].astype("float")
    log(f"- Recontagem: superhosts no top = {int(sh.sum())} de {int(sh.notna().sum())}.")
    log()

    log("## Arquivos gravados")
    for nome, s in saidas.items():
        log(f"- data/processed/{nome}.parquet  ({s.shape[0]} linhas x {s.shape[1]} colunas)")

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
