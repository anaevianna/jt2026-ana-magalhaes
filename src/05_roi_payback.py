"""Etapa 4 -- ROI / Payback.

Cruza a receita bruta projetada (Etapa 3) com preco de venda e custos do VivaReal,
calcula receita liquida, payback (meses/anos) e yield liquido por `suburb x perfil`
nos 3 cenarios. Le `data/processed/anualizacao_*` + `data/interim/vivareal.parquet`.
Escreve tabelas em `data/processed/` + `outputs/reports/roi_payback.md`.

Premissas (aprovadas no checkpoint da Etapa 3)
---------------------------------------------
- Taxas variaveis sobre a receita bruta = 23%: plataforma Airbnb 3% (taxa do
  anfitriao) + gestao Seazone 20% (ja inclui manutencao). Sem linha separada.
- `monthly_condo_fee`: vazio ou 0 -> nao informado (NaN, fica de fora);
  0 < valor <= 10 -> imputado no nivel da linha pela mediana dos valores reais
  (> 10) do mesmo `suburb x perfil` (fallback bairro -> perfil -> global);
  > 10 -> mantido. `condo_mensal` da celula = mediana da coluna resultante.
- `yearly_iptu` nao e usado (esparso/ruidoso). IPTU = 0,15% a.a. do preco.
- `cleaning_fee` = repasse -> neutro (nem receita nem custo).
- Preco de aquisicao = mediana de `sale_price` por celula, sem aparo.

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
DIR_INTERIM = RAIZ / "data" / "interim"
REL = RAIZ / "outputs" / "reports" / "roi_payback.md"

T_PLATAFORMA = 0.03
T_GESTAO = 0.20               # inclui manutencao
T_VARIAVEL = T_PLATAFORMA + T_GESTAO   # 0.23
IPTU_PCT_AA = 0.0015
CONDO_SENTINELA_MAX = 10.0
N_VIVA_CONFIAVEL = 15
N_AIR_CONFIAVEL = 10
CENARIOS = ["conserv", "base", "otim"]

R: list[str] = []


def log(txt: str = "") -> None:
    R.append(txt)
    print(txt)


def md(df: pd.DataFrame) -> str:
    return "_(vazio)_" if df.empty else df.to_markdown(index=False)


# --------------------------------------------------------------------------- #
def preparar_condo(v: pd.DataFrame) -> pd.DataFrame:
    """Classifica cada linha e imputa sentinelas (0<fee<=10) pela mediana real da celula."""
    v = v.copy()
    fee = v["monthly_condo_fee"]
    v["_zero_na"] = fee.isna() | (fee == 0)
    v["_sentinela"] = (fee > 0) & (fee <= CONDO_SENTINELA_MAX)
    v["_real"] = fee > CONDO_SENTINELA_MAX

    reais = v.loc[v["_real"], ["suburb", "perfil", "monthly_condo_fee"]]
    med_cel = reais.groupby(["suburb", "perfil"])["monthly_condo_fee"].median()
    med_bai = reais.groupby("suburb")["monthly_condo_fee"].median()
    med_per = reais.groupby("perfil")["monthly_condo_fee"].median()
    med_glob = float(reais["monthly_condo_fee"].median())

    v = v.merge(med_cel.rename("_mc"), on=["suburb", "perfil"], how="left")
    v = v.merge(med_bai.rename("_mb"), on="suburb", how="left")
    v = v.merge(med_per.rename("_mp"), on="perfil", how="left")
    fallback = v["_mc"].fillna(v["_mb"]).fillna(v["_mp"]).fillna(med_glob)

    v["condo_imp"] = np.select(
        [v["_real"], v["_sentinela"]],
        [v["monthly_condo_fee"], fallback],
        default=np.nan,
    )
    v.attrs["med_bai"] = med_bai
    v.attrs["med_per"] = med_per
    v.attrs["med_glob"] = med_glob
    return v


def tabela_custos(v: pd.DataFrame, chaves: list[str]) -> pd.DataFrame:
    """n_viva, preco (mediana + p25/p75), condo_mensal (+ fonte), iptu_anual por grupo."""
    med_bai, med_per, med_glob = v.attrs["med_bai"], v.attrs["med_per"], v.attrs["med_glob"]
    g = v.groupby(chaves)
    out = g.agg(
        n_viva=("listing_id", "size"),
        preco_aquisicao=("sale_price", "median"),
        sale_p25=("sale_price", lambda s: s.quantile(0.25)),
        sale_p75=("sale_price", lambda s: s.quantile(0.75)),
        condo_mediana_imp=("condo_imp", "median"),
        condo_n_real=("_real", "sum"),
    ).reset_index()

    def resolver(row):
        if pd.notna(row["condo_mediana_imp"]) and row["condo_n_real"] > 0:
            return pd.Series([row["condo_mediana_imp"], "celula"])
        sub = row["suburb"] if "suburb" in chaves else None
        perf = row["perfil"] if "perfil" in chaves else None
        for fonte, val in [("bairro", med_bai.get(sub) if sub is not None else np.nan),
                           ("perfil", med_per.get(perf) if perf is not None else np.nan),
                           ("global", med_glob)]:
            if pd.notna(val):
                return pd.Series([val, fonte])
        return pd.Series([np.nan, "sem_dado"])

    out[["condo_mensal", "fonte_condo"]] = out.apply(resolver, axis=1)
    out["condo_n_real"] = out["condo_n_real"].astype(int)
    out["iptu_anual"] = IPTU_PCT_AA * out["preco_aquisicao"]
    return out.drop(columns=["condo_mediana_imp"])


def calcular_roi(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for c in CENARIOS:
        rb = df[f"receita_anual_{c}"]
        rl = rb * (1 - T_VARIAVEL) - 12 * df["condo_mensal"] - df["iptu_anual"]
        df[f"receita_bruta_{c}"] = rb
        df[f"receita_liquida_{c}"] = rl
        df[f"payback_meses_{c}"] = np.where(rl > 0, df["preco_aquisicao"] / (rl / 12), np.nan)
        df[f"yield_liquido_{c}"] = rl / df["preco_aquisicao"]
    df["payback_anos_base"] = df["payback_meses_base"] / 12
    df["yield_bruto_base"] = df["receita_bruta_base"] / df["preco_aquisicao"]
    df["inviavel"] = df["receita_liquida_base"] <= 0
    return df


# --------------------------------------------------------------------------- #
def main() -> None:
    an_cel = pd.read_parquet(DIR_PROC / "anualizacao_bairro_perfil.parquet")
    an_per = pd.read_parquet(DIR_PROC / "anualizacao_perfil.parquet")
    an_bai = pd.read_parquet(DIR_PROC / "anualizacao_bairro.parquet")
    v = preparar_condo(pd.read_parquet(DIR_INTERIM / "vivareal.parquet"))

    custos_cel = tabela_custos(v, ["suburb", "perfil"])
    custos_per = tabela_custos(v, ["perfil"])
    custos_bai = tabela_custos(v, ["suburb"])

    keep_air = ["suburb", "perfil", "n_listings", "n_com_inferencia",
                "receita_anual_conserv", "receita_anual_base", "receita_anual_otim"]
    roi_cel = calcular_roi(an_cel[keep_air].merge(custos_cel, on=["suburb", "perfil"], how="inner"))
    roi_cel["confiavel"] = (roi_cel["n_com_inferencia"] >= N_AIR_CONFIAVEL) & \
                           (roi_cel["n_viva"] >= N_VIVA_CONFIAVEL)

    roi_per = calcular_roi(an_per[["perfil", "n_listings", "n_com_inferencia",
                                   "receita_anual_conserv", "receita_anual_base",
                                   "receita_anual_otim"]]
                           .merge(custos_per, on="perfil", how="inner"))
    roi_bai = calcular_roi(an_bai[["suburb", "n_listings", "n_com_inferencia",
                                   "receita_anual_conserv", "receita_anual_base",
                                   "receita_anual_otim"]]
                           .merge(custos_bai, on="suburb", how="inner"))

    sem_venda = sorted(set(zip(an_cel["suburb"], an_cel["perfil"])) -
                       set(zip(roi_cel["suburb"], roi_cel["perfil"])))

    DIR_PROC.mkdir(parents=True, exist_ok=True)
    saidas = {
        "custos_bairro_perfil": custos_cel,
        "roi_bairro_perfil": roi_cel,
        "roi_perfil": roi_per,
        "roi_bairro": roi_bai,
    }
    for nome, df in saidas.items():
        df.to_parquet(DIR_PROC / f"{nome}.parquet", index=False)

    # ------------------------------------------------------------------ relatorio
    log("# Relatorio de ROI / Payback — Etapa 4")
    log()
    log(f"_Gerado em {datetime.now():%Y-%m-%d %H:%M}. Fonte: data/processed/anualizacao_* (Etapa 3) "
        f"+ data/interim/vivareal.parquet. Saida: data/processed/roi_*, custos_*._")
    log()
    log("> ## AVISO IMPORTANTE — a ocupacao inferida (Etapa 2) e APENAS REFERENCIA")
    log("> ")
    log("> A receita bruta vem da Etapa 3, cuja ocupacao e benchmark de mercado x fator de demanda "
        "relativo (dados de 06-20/jan/2025). A ocupacao real pode diferir bastante; ha 3 cenarios "
        "(conserv/base/otim). Payback e yield sao **medianas de mercado por celula**, nao a "
        "performance de um imovel especifico.")
    log()

    log("## Premissas de custo")
    log()
    log(f"- **Taxas variaveis sobre a receita bruta = {T_VARIAVEL:.0%}**: plataforma Airbnb "
        f"{T_PLATAFORMA:.0%} (taxa do anfitriao) + gestao Seazone {T_GESTAO:.0%} (inclui manutencao).")
    log(f"- **IPTU** = {IPTU_PCT_AA:.2%} a.a. do preco de aquisicao (o campo `yearly_iptu` do "
        f"VivaReal e esparso/ruidoso e nao foi usado).")
    log(f"- **Condominio**: `monthly_condo_fee` vazio ou 0 -> nao informado (fora da mediana); "
        f"0 < valor <= {CONDO_SENTINELA_MAX:.0f} -> imputado pela mediana dos valores reais (> "
        f"{CONDO_SENTINELA_MAX:.0f}) do mesmo `suburb x perfil` (fallback bairro -> perfil -> "
        f"global); valor > {CONDO_SENTINELA_MAX:.0f} -> mantido.")
    log("- **`cleaning_fee`** = repasse ao hospede -> neutro (nem receita nem custo).")
    log("- **NAO modelado**: agua/luz/internet, seguro, contador, ITBI/cartorio/reforma na "
        "aquisicao, vacancia alem da ocupacao de mercado, IR sobre aluguel. O payback real tende a "
        "ser **maior** que o aqui calculado.")
    log()
    log(f"- Celulas Airbnb sem preco de venda no VivaReal (fora do ROI): **{len(sem_venda)}** "
        + ("— " + ", ".join(f"{a}·{b}" for a, b in sem_venda) if sem_venda else ""))
    log()

    log("## Formulas")
    log()
    log("```")
    log("receita_liquida_anual = receita_bruta_anual x (1 - 0,23) - 12 x condo_mensal - iptu_anual")
    log("payback_meses         = preco_aquisicao / (receita_liquida_anual / 12)")
    log("yield_liquido_aa      = receita_liquida_anual / preco_aquisicao")
    log("yield_bruto_aa        = receita_bruta_anual  / preco_aquisicao   (comparacao, sem custos)")
    log("```")
    log()

    conf = roi_cel[roi_cel["confiavel"]].sort_values("payback_meses_base")
    ind = roi_cel[~roi_cel["confiavel"]].sort_values("payback_meses_base")

    def tabela_roi(df: pd.DataFrame) -> pd.DataFrame:
        t = pd.DataFrame({
            "bairro · perfil": df["suburb"] + " · " + df["perfil"],
            "n_air": df["n_com_inferencia"], "n_viva": df["n_viva"],
            "preco_aquis (R$)": df["preco_aquisicao"].round(0),
            "condo/mes (R$)": df["condo_mensal"].round(0),
            "fonte_condo": df["fonte_condo"],
            "payback_anos (cons/base/otim)": df.apply(
                lambda r: f"{r.payback_meses_conserv/12:.1f} / {r.payback_meses_base/12:.1f} / "
                          f"{r.payback_meses_otim/12:.1f}", axis=1),
            "yield_liq_base": (df["yield_liquido_base"] * 100).round(1),
            "yield_bruto_base": (df["yield_bruto_base"] * 100).round(1),
        })
        return t

    log(f"## Ranking — celulas CONFIAVEIS (n_air >= {N_AIR_CONFIAVEL} e n_viva >= {N_VIVA_CONFIAVEL})")
    log()
    log("_Ordenado por payback do cenario base. `yield` em % a.a. sobre o preco de aquisicao._")
    log()
    log(md(tabela_roi(conf)))
    log()
    log("## Demais celulas — INDICATIVO (amostra pequena de um dos lados)")
    log()
    log(md(tabela_roi(ind)))
    log()

    log("## Marginal por perfil")
    log()
    mp = roi_per.sort_values("payback_meses_base")
    log(md(pd.DataFrame({
        "perfil": mp["perfil"], "n_viva": mp["n_viva"],
        "preco_aquis (R$)": mp["preco_aquisicao"].round(0),
        "condo/mes (R$)": mp["condo_mensal"].round(0),
        "payback_anos_base": (mp["payback_meses_base"] / 12).round(1),
        "yield_liq_base_%": (mp["yield_liquido_base"] * 100).round(1),
        "yield_bruto_base_%": (mp["yield_bruto_base"] * 100).round(1),
    })))
    log()
    log("## Marginal por bairro")
    log()
    mb = roi_bai.sort_values("payback_meses_base")
    log(md(pd.DataFrame({
        "suburb": mb["suburb"], "n_viva": mb["n_viva"],
        "preco_aquis (R$)": mb["preco_aquisicao"].round(0),
        "condo/mes (R$)": mb["condo_mensal"].round(0),
        "payback_anos_base": (mb["payback_meses_base"] / 12).round(1),
        "yield_liq_base_%": (mb["yield_liquido_base"] * 100).round(1),
        "yield_bruto_base_%": (mb["yield_bruto_base"] * 100).round(1),
    })))
    log()

    log("## Cross-checks")
    log()
    yb_max = conf["yield_bruto_base"].max() * 100
    log(f"- Melhor yield **bruto** entre as confiaveis: {yb_max:.1f}% a.a. Benchmark 'ate 1,4% a.m.' "
        f"(Referencia Capital) ~= 16,8% a.a. -> nossas celulas ficam abaixo porque usam a **mediana** "
        f"de preco de venda de Itapema (alta) e ocupacao de mercado, nao entrada barata / ocupacao de "
        f"pico.")
    log(f"- Payback base das confiaveis: {conf['payback_anos_base'].min():.1f} a "
        f"{conf['payback_anos_base'].max():.1f} anos.")
    log(f"- Monotonia payback otim <= base <= conserv: "
        f"{int((conf['payback_meses_otim'] <= conf['payback_meses_base']).all() and (conf['payback_meses_base'] <= conf['payback_meses_conserv']).all())} (1 = ok).")
    log(f"- Celulas inviaveis (receita liquida base <= 0): {int(roi_cel['inviavel'].sum())}.")
    log()

    log("## Semente da tese (Etapa 6) — compactos no Centro")
    log()
    ordenado = roi_cel.sort_values("payback_meses_base").reset_index(drop=True)
    for alvo in [("Centro", "apartamento Studio/1q"), ("Centro", "apartamento 2q"),
                 ("Meia Praia", "apartamento Studio/1q")]:
        m = ordenado[(ordenado["suburb"] == alvo[0]) & (ordenado["perfil"] == alvo[1])]
        if not m.empty:
            i = m.index[0]
            row = m.iloc[0]
            log(f"- **{alvo[0]} · {alvo[1]}**: posicao {i+1}/{len(ordenado)} no ranking de payback "
                f"(base {row.payback_meses_base/12:.1f} anos, yield liq {row.yield_liquido_base*100:.1f}% a.a., "
                f"preco mediano R$ {row.preco_aquisicao:,.0f}) — confiavel={bool(row.confiavel)}")
    melhor = ordenado.iloc[0]
    log(f"- Melhor payback geral: **{melhor.suburb} · {melhor.perfil}** "
        f"({melhor.payback_meses_base/12:.1f} anos) — confiavel={bool(melhor.confiavel)}")
    log()

    log("## Conferencia manual")
    log()
    r = conf.iloc[0]
    rb = r["receita_anual_base"]
    rl = rb * (1 - T_VARIAVEL) - 12 * r["condo_mensal"] - r["iptu_anual"]
    log(f"- **{r['suburb']} · {r['perfil']}** (cenario base):")
    log(f"  - receita bruta anual = R$ {rb:,.0f}")
    log(f"  - (1 - 0,23) x {rb:,.0f} = R$ {rb*(1-T_VARIAVEL):,.0f}")
    log(f"  - - 12 x condo {r['condo_mensal']:,.0f} = - R$ {12*r['condo_mensal']:,.0f}")
    log(f"  - - IPTU {IPTU_PCT_AA:.2%} x {r['preco_aquisicao']:,.0f} = - R$ {r['iptu_anual']:,.0f}")
    log(f"  - receita liquida anual = R$ {rl:,.0f}  ->  mensal R$ {rl/12:,.0f}")
    log(f"  - payback = {r['preco_aquisicao']:,.0f} / {rl/12:,.0f} = "
        f"**{r['preco_aquisicao']/(rl/12):.0f} meses ({r['preco_aquisicao']/(rl/12)/12:.1f} anos)**")
    log(f"  - confere com a tabela: {r['payback_meses_base']:.0f} meses")
    log()

    log("## Arquivos gravados")
    for nome, df in saidas.items():
        log(f"- data/processed/{nome}.parquet  ({df.shape[0]} linhas x {df.shape[1]} colunas)")

    REL.parent.mkdir(parents=True, exist_ok=True)
    REL.write_text("\n".join(R), encoding="utf-8")
    print(f"\nRelatorio salvo em {REL.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
