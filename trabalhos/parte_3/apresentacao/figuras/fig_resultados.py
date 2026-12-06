"""Figuras do experimento final (resultados/final): CBOA x DE adaptativa.

Uso (na pasta parte_3):  venv/bin/python apresentacao/figuras/fig_resultados.py
Rode antes: src/experimento.py e src/analise.py.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from gera_figuras import plt, salva, AZUL, ESCURO, CINZA, CLARO, VERMELHO, P3

FINAL = P3 / "resultados" / "final"
ALGS = ["CBOA", "DEA"]
ROTULO = {"CBOA": "CBOA", "DEA": "DE adapt."}
COR = {"CBOA": ESCURO, "DEA": AZUL}
OTIMO = {"F5": 0, "F8": -12569.486618, "F9": 0, "F10": 0, "F1": 0}

v = defaultdict(list)
with open(FINAL / "execucoes.csv") as fh:
    for r in csv.DictReader(fh):
        v[(r["alg"], r["instancia"])].append(float(r["fbest"]))
R = len(v[("CBOA", "F1")])


def vies_origem():
    """CBOA com o otimo na origem (F) x deslocado (Fs), dados do experimento final."""
    nomes = {"F1": "F1 (Esfera)", "F9": "F9 (Rastrigin)", "F10": "F10 (Ackley)"}
    fig, axs = plt.subplots(1, 3, figsize=(6.6, 2.5))
    rng = np.random.default_rng(0)
    for ax, f in zip(axs, nomes):
        for k, (inst, cor) in enumerate([(f, ESCURO), (f + "s", AZUL)]):
            y = np.array(v[("CBOA", inst)])
            ax.scatter(k + rng.uniform(-0.15, 0.15, y.size), y, s=8, color=cor, alpha=0.7, zorder=3)
            ax.hlines(np.median(y), k - 0.28, k + 0.28, color=cor, lw=2.2, zorder=4)
        ax.set_xticks([0, 1], ["ótimo em 0", "deslocado"])
        ax.set_xlim(-0.6, 1.6); ax.set_ylim(bottom=0)
        ax.set_title(nomes[f], fontsize=10)
    axs[0].set_ylabel("melhor $f$ do CBOA (menor é melhor)")
    fig.tight_layout()
    salva(fig, "vies_origem.pdf")


def taxa_sucesso():
    """Acertos do CBOA nas multimodais em que ele falha (sucesso.csv do analise.py)."""
    linhas = {r["instancia"]: r for r in csv.DictReader(open(FINAL / "sucesso.csv"))}
    nomes = ["F15", "F19", "F20", "F14", "F8"]
    taxas = [int(linhas[f]["acertos_CBOA"]) for f in nomes]
    fig, ax = plt.subplots(figsize=(4.6, 2.3))
    ax.barh(nomes, taxas, color=[AZUL if t == R else VERMELHO for t in taxas], height=0.6)
    for i, t in enumerate(taxas):
        ax.text(t + 0.6, i, f"{t}/{R}", va="center", fontsize=10)
    ax.set_xlim(0, R * 1.18)
    ax.set_xlabel("execuções do CBOA que atingiram o ótimo global")
    fig.tight_layout()
    salva(fig, "taxa_sucesso.pdf")


def placar():
    linhas = {r["conjunto"]: r for r in csv.DictReader(open(FINAL / "placar.csv"))}
    conj = [("originais", "Originais (F1–F23)"), ("deslocadas", "Deslocadas (F1s–F13s)")]
    fig, ax = plt.subplots(figsize=(6.0, 1.6))
    for k, (c, rot) in enumerate(conj):
        w, t, d = (int(linhas[c][x]) for x in ("vitorias_DEA", "empates", "vitorias_CBOA"))
        for x0, n, cor, txt in ((0, w, AZUL, "white"), (w, t, CLARO, ESCURO), (w + t, d, ESCURO, "white")):
            if n:
                ax.barh(k, n, left=x0, color=cor, height=0.6, edgecolor=CINZA if cor == CLARO else cor, lw=0.4)
                ax.text(x0 + n / 2, k, str(n), ha="center", va="center", fontsize=10, color=txt)
    ax.set_yticks(range(2), [r for _, r in conj]); ax.invert_yaxis()
    ax.set_xticks([]); ax.spines["bottom"].set_visible(False)
    fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in (AZUL, CLARO, ESCURO)],
               labels=["DE adaptativa vence", "empate", "CBOA vence"], loc="lower center", ncol=3,
               frameon=False, fontsize=9, bbox_to_anchor=(0.6, -0.2))
    fig.tight_layout()
    salva(fig, "placar.pdf")


def boxplots(nomes, arquivo):
    fig, axs = plt.subplots(1, len(nomes), figsize=(1.25 * len(nomes), 2.4))
    for ax, i in zip(axs, nomes):
        b = ax.boxplot([v[(a, i)] for a in ALGS], widths=0.55, patch_artist=True,
                       medianprops=dict(color="white", lw=1.6),
                       flierprops=dict(marker="o", ms=3, mfc=CINZA, mec="none"))
        for k, a in enumerate(ALGS):
            b["boxes"][k].set_facecolor(COR[a]); b["boxes"][k].set_edgecolor(COR[a])
            for el in ("whiskers", "caps"):
                for ln in b[el][2 * k:2 * k + 2]:
                    ln.set_color(COR[a])
        ax.set_xticks([1, 2], ["CBOA", "DE"], fontsize=8)
        ax.set_title(i, fontsize=10)
        ax.tick_params(axis="y", labelsize=7)
        ax.yaxis.get_offset_text().set_fontsize(7)
    fig.tight_layout()
    salva(fig, arquivo)


def convergencia(nomes, arquivo):
    d = np.load(FINAL / "curvas.npz")
    pts = d["pontos"]
    fig, axs = plt.subplots(1, len(nomes), figsize=(2.2 * len(nomes), 2.4))
    for ax, i in zip(axs, nomes):
        ot = OTIMO[i.rstrip("s")]
        for a in ALGS:
            y = np.maximum(np.nanmedian(d[f"{a}|{i}"], axis=0) - ot, 1e-16)
            ax.plot(pts, y, color=COR[a], lw=1.6, label=ROTULO[a])
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_title(i, fontsize=10)
        ax.set_xlabel("avaliações", fontsize=8)
        ax.tick_params(labelsize=7)
    axs[0].set_ylabel("$f - f^*$ (mediana)", fontsize=8)
    axs[-1].legend(fontsize=7, frameon=False)
    fig.tight_layout()
    salva(fig, arquivo)


if __name__ == "__main__":
    vies_origem()
    taxa_sucesso()
    placar()
    boxplots(["F5", "F7", "F8", "F14", "F20", "F1s", "F9s"], "boxplots.pdf")
    convergencia(["F8", "F5", "F9s"], "convergencia.pdf")
