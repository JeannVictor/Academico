"""Figura do ajuste: posto medio de cada configuracao, agrupado por populacao.

Uso (na pasta parte_3):  venv/bin/python apresentacao/figuras/fig_ajuste.py   (depois de src/ajuste.py)
"""
import csv, sys
from pathlib import Path
import numpy as np
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from gera_figuras import plt, salva, AZUL, ESCURO, CINZA, VERMELHO, P3

linhas = list(csv.DictReader(open(P3 / "resultados/ajuste/ranking.csv")))
pops = sorted({int(r["pop"]) for r in linhas})
pbs = sorted({float(r["p_best"]) for r in linhas})
marca = dict(zip(pbs, ["v", "o", "^"]))
melhor = linhas[0]

fig, ax = plt.subplots(figsize=(4.6, 2.5))
for r in linhas:
    i, pb, y = pops.index(int(r["pop"])), float(r["p_best"]), float(r["posto_medio"])
    dx = (pbs.index(pb) - 1) * 0.15
    escolhida = r is melhor
    ax.scatter(i + dx, y, marker=marca[pb], s=40 if escolhida else 22,
               color=AZUL if escolhida else ESCURO, zorder=3)
for i, p in enumerate(pops):
    m = np.mean([float(r["posto_medio"]) for r in linhas if int(r["pop"]) == p])
    ax.hlines(m, i - 0.3, i + 0.3, color=CINZA, lw=2, zorder=2)
ax.set_xticks(range(len(pops)), [f"pop = {p}" for p in pops], fontsize=8)
ax.set_ylabel("posto médio (menor é melhor)", fontsize=8)
ax.invert_yaxis()
ax.legend(handles=[plt.Line2D([], [], marker=marca[pb], ls="", color=ESCURO, label=f"$p_{{best}}$ = {pb:g}")
                   for pb in pbs], fontsize=7, frameon=False, loc="lower right")
fig.tight_layout()
salva(fig, "ajuste_pop.pdf")
