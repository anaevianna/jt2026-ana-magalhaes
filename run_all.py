"""Orquestrador da pipeline de analise.

Uso:
    python run_all.py --ate 1a      # roda ate a etapa 1a (descoberta) -- unico disponivel nesta rodada

As etapas seguintes (1b limpeza, 2 metricas, ...) serao adicionadas conforme
forem aprovadas nos checkpoints.
"""

from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"

# ordem -> (rotulo, arquivo)
ETAPAS: list[tuple[str, str]] = [
    ("1a", "01_descoberta.py"),
    ("1b", "02_limpeza.py"),
    ("2", "03_metricas_base.py"),
    ("3", "04_anualizacao.py"),
    ("4", "05_roi_payback.py"),
    ("5", "06_caracteristicas.py"),
    ("6", "07_tese_compactos.py"),
    ("7", "08_dashboards.py"),
]


def main() -> None:
    rotulos = [r for r, _ in ETAPAS]
    ap = argparse.ArgumentParser(description="Pipeline de analise Itapema")
    ap.add_argument("--ate", choices=rotulos, default=rotulos[-1],
                    help=f"Executa da primeira etapa ate esta (default: {rotulos[-1]})")
    args = ap.parse_args()

    limite = rotulos.index(args.ate)
    for rotulo, arquivo in ETAPAS[: limite + 1]:
        caminho = SRC / arquivo
        print(f"\n=== Etapa {rotulo} — {arquivo} ===")
        sys.path.insert(0, str(SRC))
        runpy.run_path(str(caminho), run_name="__main__")


if __name__ == "__main__":
    main()
