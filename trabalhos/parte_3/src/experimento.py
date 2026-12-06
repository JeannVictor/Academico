"""Experimento final: CBOA x DE adaptativa (DEA) nas 36 instancias de teste.

Protocolo (fixado antes de rodar; ver notas/decisoes.md):
  - Instancias: F1-F23 originais + F1s-F13s deslocadas (instancias.instancias_teste()).
  - Orcamento: 86.948 avaliacoes por execucao (o que o CBOA gasta com N = 30, T = 1000).
  - CBOA: configuracao do artigo (N = 30, T = 1000), codigo identico ao da etapa 2.
  - DEA: configuracao escolhida no ajuste (src/ajuste.py).
  - 51 execucoes por algoritmo e instancia, como manda o protocolo da CEC 2017 ("Runs / problem: 51",
    Awad et al., 2016). A execucao r de cada instancia usa a mesma semente nos dois algoritmos.
  - A curva de convergencia e medida por fora (ContaAvaliacoes) em 60 pontos log-espacados.

Uso:   python src/experimento.py [--runs 51] [--workers 12] [--algs CBOA DEA] [--inst F1 F8 ...]
Saida: resultados/final/execucoes.csv  (alg, instancia, run, fbest, tempo_s)
       resultados/final/curvas.npz     (chave "alg|instancia" -> matriz runs x pontos; "pontos")
Obs.: com varios processos em paralelo o tempo por execucao fica inflado; ele serve so para
comparacao relativa entre os algoritmos, rodados nas mesmas condicoes.
"""
import argparse, csv, time
import multiprocessing as mp
from pathlib import Path
import numpy as np
import benchmarks as B
from cboa import cboa
from dea import dea
from instancias import instancias_teste
from orcamento import ContaAvaliacoes, ORCAMENTO

SAIDA = Path(__file__).resolve().parent.parent / "resultados" / "final"
INST = instancias_teste()
ALGS = ["CBOA", "DEA"]
PONTOS = np.unique(np.round(np.logspace(np.log10(30), np.log10(ORCAMENTO), 60)).astype(int))


def roda(alg, fn, lb, ub, dim, rng):
    if alg == "CBOA":
        return cboa(fn, lb, ub, dim, 30, 1000, rng)[0]
    return dea(fn, lb, ub, dim, rng=rng)[0]


def uma_execucao(args):
    alg, nome, r, semente = args
    fn, lb, ub, dim = INST[nome]
    rng = np.random.default_rng(semente)
    B.set_rng(rng)                                   # ruido de F7 vem do mesmo gerador
    cont = ContaAvaliacoes(fn)
    t0 = time.perf_counter()
    fb = roda(alg, cont, lb, ub, dim, rng)
    dt = time.perf_counter() - t0
    assert cont.n == ORCAMENTO, (alg, nome, cont.n)  # orcamento identico para todos
    return alg, nome, r, float(fb), dt, cont.curva(PONTOS)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=51)
    ap.add_argument("--workers", type=int, default=12)
    ap.add_argument("--algs", nargs="*", default=ALGS)
    ap.add_argument("--inst", nargs="*", default=list(INST))
    ap.add_argument("--outdir", type=Path, default=SAIDA)
    a = ap.parse_args()
    a.outdir.mkdir(parents=True, exist_ok=True)

    todas = list(INST)
    sementes = np.random.SeedSequence(20261207).spawn(len(todas) * a.runs)
    tarefas = [(alg, nome, r, sementes[todas.index(nome) * a.runs + r])
               for nome in a.inst for alg in a.algs for r in range(a.runs)]
    # as execucoes mais longas (DEA) primeiro, para equilibrar a carga entre os processos
    tarefas.sort(key=lambda t: t[0] == "CBOA")
    print(f"{len(tarefas)} execucoes ({len(a.algs)} algoritmos x {len(a.inst)} instancias x {a.runs})", flush=True)

    res, t0 = [], time.time()
    with mp.get_context("fork").Pool(a.workers) as p:
        for i, x in enumerate(p.imap_unordered(uma_execucao, tarefas, chunksize=2), 1):
            res.append(x)
            if i % 200 == 0 or i == len(tarefas):
                print(f"  {i}/{len(tarefas)} execucoes ({time.time() - t0:.0f} s)", flush=True)

    res.sort(key=lambda x: (todas.index(x[1]), a.algs.index(x[0]), x[2]))
    with open(a.outdir / "execucoes.csv", "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["alg", "instancia", "run", "fbest", "tempo_s"])
        for alg, nome, r, fb, dt, _ in res:
            w.writerow([alg, nome, r, repr(fb), f"{dt:.3f}"])
    curvas = {f"{alg}|{nome}": np.array([x[5] for x in res if x[0] == alg and x[1] == nome])
              for nome in a.inst for alg in a.algs}
    np.savez_compressed(a.outdir / "curvas.npz", pontos=PONTOS, **curvas)
    print(f"Salvo em {a.outdir}")
