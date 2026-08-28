"""Constantes e helpers compartilhados pela pipeline."""

from __future__ import annotations

import ast
import unicodedata

import numpy as np
import pandas as pd

# Tokens de texto que representam ausencia de valor nas bases brutas.
TOKENS_FALTANTES = ["", "<NA>", "none", "None", "nan", "NaN", "null", "NULL", "NA"]

# Rotulo unico para bairro nao identificado (none / vazio / nome de cidade / Lameiro).
SEM_BAIRRO = "Sem bairro"

# chave normalizada (minusculas, sem acento, espacos colapsados) -> grafia canonica.
_MAPA_SUBURB = {
    "meia praia": "Meia Praia",
    "meia praia - frente mar": "Meia Praia",
    "ocean tower": "Meia Praia",
    "centro": "Centro",
    "morretes": "Morretes",
    "tabuleiro dos oliveiras": "Tabuleiro dos Oliveiras",
    "tabuleiro": "Tabuleiro dos Oliveiras",
    "taboleiro": "Tabuleiro dos Oliveiras",
    "casa branca": "Casa Branca",
    "alto sao bento": "Alto São Bento",
    "ilhota": "Ilhota",
    "varzea": "Várzea",
    "canto da praia": "Canto da Praia",
    "sertao do trombudo": "Sertão do Trombudo",
    "sertaozinho": "Sertãozinho",
    "leopoldo zarling": "Leopoldo Zarling",
    "areal": "Areal",
    "jardim praiamar": "Jardim Praia Mar",
    "jardim praia mar": "Jardim Praia Mar",
    "andorinha": "Andorinha",
    "castelo branco": "Castelo Branco",
    "estreito": "Estreito",
    "none": SEM_BAIRRO,
    "lameiro": SEM_BAIRRO,
    "itapema": SEM_BAIRRO,
    "": SEM_BAIRRO,
}


def chave_norm(s: str) -> str:
    """minusculas, sem acento, sem espacos duplicados nas pontas."""
    s = (s or "").strip().lower()
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode("ascii")
    return " ".join(s.split())


def normalizar_suburb(serie: pd.Series) -> tuple[pd.Series, dict[str, str]]:
    """Aplica o mapa de grafias. Retorna (serie_normalizada, {grafia_original: canonica})."""
    original = serie.fillna("").astype(str)
    canon = original.map(lambda v: _MAPA_SUBURB.get(chave_norm(v), v.strip()))
    trocas = {
        o: c for o, c in zip(original, canon) if o != c
    }
    return canon, trocas


def para_numero(serie: pd.Series) -> pd.Series:
    return pd.to_numeric(serie.replace(TOKENS_FALTANTES, np.nan), errors="coerce")


def para_booleano(serie: pd.Series) -> pd.Series:
    m = {"true": True, "false": False, "True": True, "False": False}
    return serie.map(m).astype("boolean")


def para_data(serie: pd.Series) -> pd.Series:
    return pd.to_datetime(serie.replace(TOKENS_FALTANTES, np.nan), errors="coerce")


def contar_lista_json(s) -> float:
    """Nº de itens de uma string tipo `["a", "b", "c"]`. NaN se não parsear."""
    if not isinstance(s, str) or not s.strip():
        return np.nan
    try:
        v = ast.literal_eval(s)
        return float(len(v)) if isinstance(v, (list, tuple)) else np.nan
    except (ValueError, SyntaxError):
        return np.nan


def faixa_quartos(n: float) -> str:
    """Faixa de quartos para o campo `perfil` (plano: Studio/1q, 2q, 3q, 4q+)."""
    if pd.isna(n):
        return "quartos_desconhecido"
    n = int(n)
    if n <= 1:
        return "Studio/1q"
    if n == 2:
        return "2q"
    if n == 3:
        return "3q"
    return "4q+"


def montar_perfil(tipo: pd.Series, quartos: pd.Series) -> pd.Series:
    faixa = quartos.map(faixa_quartos)
    return tipo.fillna("tipo_desconhecido").str.strip() + " " + faixa
