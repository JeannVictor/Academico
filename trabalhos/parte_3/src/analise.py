"""Analise estatistica do experimento final: CBOA x DE adaptativa (aula 23).

Regras declaradas ANTES de olhar os resultados:
  - Tolerancia de empate: valores arredondados para 8 casas decimais (diferencas < 1e-8 empatam;
    a CEC 2017 tambem trata erros < 1e-8 como zero). Assim 0 contra 1e-85 e empate, e nao vitoria.
  - Por instancia: mediana, IQR, media, desvio, melhor e pior das 51 execucoes. Mann-Whitney
    bilateral, alfa = 0,05 (execucoes de algoritmos diferentes sao independentes: aula 23, slide 24).
    Se p < 0,05, vence quem tem a menor mediana (empate na mediana: menor media); senao, empate.
  - Global: Wilcoxon pareado sobre as medianas por instancia, bilateral, alfa = 0,05 (dois algoritmos
    nas mesmas instancias: aula 23, slide 23).
  - Taxa de acerto: execucoes com erro <= 1e-4 * max(1, |f*|) em relacao ao otimo conhecido.
  - Tudo separado por conjunto: originais (F1-F23), deslocadas (F1s-F13s) e todas (36).

Uso:   python src/analise.py
Saida: resultados/final/resumo.csv, placar.csv, sucesso.csv, testes_globais.txt, tabela_final.tex
"""
import csv
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu, wilcoxon

PASTA = Path(__file__).resolve().parent.parent / "resultados" / "final"
ALGS = ["CBOA", "DEA"]
CASAS, ALFA = 8, 0.05
# otimos globais conhecidos (as deslocadas tem o mesmo valor otimo; F8s e F7 ficam de fora da taxa)
OTIMO = {"F1": 0, "F2": 0, "F3": 0, "F4": 0, "F5": 0, "F6": 0, "F8": -12569.486618, "F9": 0, "F10": 0,
         "F11": 0, "F12": 0, "F13": 0, "F14": 0.998003838, "F15": 0.000307486, "F16": -1.031628453,
         "F17": 0.397887358, "F18": 3.0, "F19": -3.862782148, "F20": -3.321995172, "F21": -10.153199679,
         "F22": -10.402940567, "F23": -10.536409816}


def carrega():
    v = defaultdict(list)
    with open(PASTA / "execucoes.csv") as fh:
        for r in csv.DictReader(fh):
            v[(r["alg"], r["instancia"])].append(float(r["fbest"]))
    inst = list(dict.fromkeys(i for _, i in v))
    return {k: np.round(np.array(x), CASAS) for k, x in v.items()}, inst


def conjunto(nome):
    return "deslocadas" if nome.endswith("s") else "originais"


def otimo(nome):
    if nome == "F8s":
        return None
    return OTIMO.get(nome.rstrip("s"))


def compara(a, b):
    """+1 se a vence, -1 se b vence, 0 empate (Mann-Whitney, alfa 0,05)."""
    if np.ptp(np.r_[a, b]) == 0:
        return 0, 1.0
    p = mannwhitneyu(a, b, alternative="two-sided").pvalue
    if p >= ALFA:
        return 0, p
    ma, mb = np.median(a), np.median(b)
    if ma != mb:
        return (1 if ma < mb else -1), p
    return (1 if a.mean() < b.mean() else -1), p


def fmt(x):
    if x == 0:
        return "0"
    if abs(x) >= 1e4 or abs(x) < 1e-3:
        m, e = f"{x:.2e}".split("e")
        return f"${m.replace('.', '{,}')}\\times10^{{{int(e)}}}$"
    return f"${x:.4g}$".replace(".", "{,}")


if __name__ == "__main__":
    v, inst = carrega()
    R = len(v[("CBOA", inst[0])])

    # ---------------------------------------------------------------- resumo por instancia
    with open(PASTA / "resumo.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["instancia", "alg", "mediana", "iqr", "media", "desvio", "melhor", "pior"])
        for i in inst:
            for a in ALGS:
                x = v[(a, i)]
                q1, q3 = np.percentile(x, [25, 75])
                w.writerow([i, a, repr(np.median(x)), repr(q3 - q1), repr(x.mean()), repr(x.std(ddof=1)),
                            repr(x.min()), repr(x.max())])

    # ---------------------------------------------------------------- placar por instancia
    res = {i: compara(v[("DEA", i)], v[("CBOA", i)]) for i in inst}
    placar = defaultdict(lambda: [0, 0, 0])
    for i, (s, _) in res.items():
        for c in (conjunto(i), "todas"):
            placar[c][{1: 0, 0: 1, -1: 2}[s]] += 1
    with open(PASTA / "placar.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["conjunto", "vitorias_DEA", "empates", "vitorias_CBOA"])
        for c in ("originais", "deslocadas", "todas"):
            w.writerow([c, *placar[c]])
    print(f"Placar DEA x CBOA por instancia (Mann-Whitney 5%, {R} execucoes):")
    for c in ("originais", "deslocadas", "todas"):
        print(f"  {c:>10}: DEA vence {placar[c][0]}, empate {placar[c][1]}, CBOA vence {placar[c][2]}")
    for nome, s in (("DEA vence", 1), ("CBOA vence", -1), ("empate", 0)):
        print(f"  {nome}: " + ", ".join(i for i in inst if res[i][0] == s))

    # ---------------------------------------------------------------- taxa de acerto
    with open(PASTA / "sucesso.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["instancia", *[f"acertos_{a}" for a in ALGS], "execucoes"])
        for i in inst:
            ot = otimo(i)
            if ot is None or i.rstrip("s") == "F7":
                continue
            ac = [int(np.sum(np.abs(v[(a, i)] - ot) <= 1e-4 * max(1.0, abs(ot)))) for a in ALGS]
            w.writerow([i, *ac, R])

    # ---------------------------------------------------------------- Wilcoxon entre instancias
    linhas = []
    for titulo, sel in [("Todas", inst), ("Originais F1-F23", [i for i in inst if conjunto(i) == "originais"]),
                        ("Deslocadas F1s-F13s", [i for i in inst if conjunto(i) == "deslocadas"])]:
        mc = np.array([np.median(v[("CBOA", i)]) for i in sel])
        md = np.array([np.median(v[("DEA", i)]) for i in sel])
        d = md - mc
        nz = int(np.sum(d != 0))
        p = wilcoxon(md, mc, zero_method="wilcox").pvalue if nz else 1.0
        linhas.append(f"{titulo} ({len(sel)} instancias): medianas diferentes em {nz}; "
                      f"DEA menor em {int(np.sum(d < 0))}, CBOA menor em {int(np.sum(d > 0))}; "
                      f"Wilcoxon p = {p:.3g} -> {'diferenca significativa' if p < ALFA else 'sem diferenca significativa'}")
    (PASTA / "testes_globais.txt").write_text("\n".join(linhas) + "\n")
    print("\n" + "\n".join(linhas))

    # ---------------------------------------------------------------- tabela LaTeX (relatorio)
    sinal = {1: "$+$", 0: "$\\approx$", -1: "$-$"}
    with open(PASTA / "tabela_final.tex", "w") as fh:
        fh.write(f"% gerado por src/analise.py: mediana (IQR) de {R} execucoes; menor mediana em negrito;\n"
                 "% ultima coluna: DEA x CBOA pelo Mann-Whitney 5% (+ DEA vence, - CBOA vence, aprox. empate)\n")
        for i in inst:
            meds = [np.median(v[(a, i)]) for a in ALGS]
            cel = []
            for a, m in zip(ALGS, meds):
                q1, q3 = np.percentile(v[(a, i)], [25, 75])
                t = f"{fmt(m)} ({fmt(q3 - q1)})"
                cel.append(f"\\textbf{{{t}}}" if m == min(meds) and meds[0] != meds[1] else t)
            fh.write(f"{i} & " + " & ".join(cel) + f" & {sinal[res[i][0]]} \\\\\n")
    print(f"\nArquivos em {PASTA}")
