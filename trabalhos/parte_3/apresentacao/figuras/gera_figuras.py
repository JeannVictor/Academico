"""Estilo comum das figuras (cores e fonte dos slides) e a figura das paisagens F1 x F9.

Uso (na pasta parte_3):  venv/bin/python apresentacao/figuras/gera_figuras.py
As figuras com dados do experimento ficam em fig_resultados.py; a do ajuste, em fig_ajuste.py.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import subprocess

# Latin Modern Sans = mesma familia (Computer Modern Sans) usada nos slides do Beamer.
# Se o LaTeX nao estiver instalado, cai para a fonte padrao do matplotlib.
try:
    _lm = subprocess.run(["kpsewhich", "lmsans10-regular.otf"], capture_output=True, text=True).stdout.strip()
    if _lm:
        font_manager.fontManager.addfont(_lm)
except FileNotFoundError:
    pass

AQUI = Path(__file__).resolve().parent
P3 = AQUI.parent.parent
sys.path.insert(0, str(P3 / "src"))
import benchmarks as B

AZUL, ESCURO, CINZA, CLARO = "#007AFF", "#3D3D46", "#9E9EA2", "#E9E9E9"
VERMELHO = "#E0245E"
plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Latin Modern Sans", "DejaVu Sans"],
    "mathtext.fontset": "cm",
    "font.size": 10, "axes.edgecolor": ESCURO, "axes.labelcolor": ESCURO,
    "xtick.color": ESCURO, "ytick.color": ESCURO, "text.color": ESCURO,
    "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 3,
})


def salva(fig, nome):
    fig.savefig(AQUI / nome, bbox_inches="tight")
    plt.close(fig)
    print("ok", nome)


def paisagens():
    """F1 (unimodal) x F9 (multimodal) em 2D."""
    fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.8))
    for ax, (nome, titulo, lim) in zip(axs, [("F1", "F1 (Esfera): unimodal", 5.12),
                                            ("F9", "F9 (Rastrigin): multimodal", 5.12)]):
        fn = B.FUNCS[nome][0]
        g = np.linspace(-lim, lim, 300)
        X, Y = np.meshgrid(g, g)
        Z = np.array([[fn(np.array([x, y])) for x in g] for y in g])
        ax.contourf(X, Y, Z, levels=30, cmap="Blues_r")
        ax.plot(0, 0, marker="*", color=VERMELHO, ms=12, mec="white")
        ax.set_title(titulo, fontsize=10)
        ax.set_aspect("equal"); ax.set_xticks([-5, 0, 5]); ax.set_yticks([-5, 0, 5])
        ax.set_xlabel("$x_1$"); ax.set_ylabel("$x_2$")
    fig.tight_layout()
    salva(fig, "paisagens.pdf")


if __name__ == "__main__":
    paisagens()
