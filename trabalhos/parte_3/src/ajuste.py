"""Ajuste de parametros da DE adaptativa em instancias SEPARADAS das de teste (aula 23, slides 17-18).

Protocolo (definido antes de rodar):
  - Instancias: A1..A13 = F1-F13 em n = 30, deslocadas com outra semente (ver instancias.py).
  - Orcamento: 86.948 avaliacoes por execucao (o mesmo do teste).
  - Grade: pop {20, 30, 50, 75, 100} x p_best {0,05; 0,1; 0,2} = 15 configuracoes.
    c = 0,1 fica no valor recomendado pelo JADE.
  - 10 execucoes por configuracao e instancia; mesmas sementes para todas as configuracoes.
  - Resumo por instancia: mediana das execucoes, arredondada em 8 casas (empate abaixo de 1e-8).
  - Criterio: menor posto medio entre as 13 instancias (posto 1 = melhor mediana).
  - Teste de Friedman para saber se a escolha importa de fato.

Uso:   python src/ajuste.py [--runs 10] [--workers 12]
Saida: resultados/ajuste/execucoes.csv e resultados/ajuste/ranking.csv
"""
import argparse, csv, itertools
import multiprocessing as mp
from pathlib import Path
import numpy as np
from scipy.stats import friedmanchisquare, rankdata
import benchmarks as B
from dea import dea
from instancias import instancias_ajuste, ORCAMENTO_AJUSTE

SAIDA = Path(__file__).resolve().parent.parent / "resultados" / "ajuste"
GRADE = dict(pop=[20, 30, 50, 75, 100], p_best=[0.05, 0.1, 0.2])
INST = instancias_ajuste()


def configs():
    return [dict(zip(GRADE, v)) for v in itertools.product(*GRADE.values())]


def uma_execucao(args):
    k, cfg, nome, semente = args
    fn, lb, ub, dim = INST[nome]
    rng = np.random.default_rng(semente)
    B.set_rng(rng)                                  # ruido de F7 reprodutivel
    fb, _, _ = dea(fn, lb, ub, dim, max_evals=ORCAMENTO_AJUSTE, rng=rng, **cfg)
    return k, nome, float(fb)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=10)
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    SAIDA.mkdir(parents=True, exist_ok=True)

    cfgs, nomes = configs(), list(INST)
    sementes = np.random.SeedSequence(4242).spawn(len(nomes) * a.runs)
    tarefas = [(k, cfg, nome, sementes[i * a.runs + r])
               for k, cfg in enumerate(cfgs) for i, nome in enumerate(nomes) for r in range(a.runs)]
    print(f"{len(cfgs)} configuracoes x {len(nomes)} instancias x {a.runs} execucoes = {len(tarefas)}", flush=True)
    with mp.get_context("fork").Pool(a.workers) as p:
        res = p.map(uma_execucao, tarefas, chunksize=4)

    with open(SAIDA / "execucoes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["config", *GRADE, "instancia", "fbest"])
        for k, nome, fb in res:
            w.writerow([k, *cfgs[k].values(), nome, repr(fb)])

    # medianas (configuracao x instancia), arredondadas: diferencas < 1e-8 empatam
    med = np.round([[np.median([fb for kk, nn, fb in res if kk == k and nn == nome]) for nome in nomes]
                    for k in range(len(cfgs))], 8)
    postos = np.column_stack([rankdata(med[:, j]) for j in range(len(nomes))])
    medio = postos.mean(axis=1)
    stat, pval = friedmanchisquare(*postos)

    ordem = np.argsort(medio, kind="stable")
    with open(SAIDA / "ranking.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["posicao", "config", *GRADE, "posto_medio"])
        for pos, k in enumerate(ordem, 1):
            w.writerow([pos, k, *cfgs[k].values(), f"{medio[k]:.3f}"])

    print(f"\nFriedman entre as {len(cfgs)} configuracoes: estatistica = {stat:.2f}, p = {pval:.3g}")
    for pos, k in enumerate(ordem, 1):
        print(f"{pos:>3}  pop={cfgs[k]['pop']:<4} p_best={cfgs[k]['p_best']:<5} posto medio = {medio[k]:.2f}")
    print("\nPosto medio por valor de cada parametro:")
    for chave, valores in GRADE.items():
        print(f"  {chave:>7}: " + "   ".join(
            f"{v} -> {np.mean([medio[k] for k in range(len(cfgs)) if cfgs[k][chave] == v]):.2f}" for v in valores))
    print(f"\nSalvo em {SAIDA}")
