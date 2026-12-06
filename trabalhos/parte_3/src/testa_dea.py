"""Testes de sanidade da DE adaptativa (dea.py) e do contador de avaliacoes.

Uso:  python src/testa_dea.py
Verifica, com orcamento reduzido para ser rapido:
  1. o orcamento nunca e ultrapassado e e usado por inteiro;
  2. nenhum ponto avaliado sai da caixa [lb, ub];
  3. a mesma semente gera exatamente o mesmo resultado;
  4. o contador externo (ContaAvaliacoes) concorda com o interno e a curva nunca piora;
  5. o valor devolvido e o de f no ponto devolvido;
  6. com o orcamento completo, o melhor valor bate com a melhor avaliacao registrada.
"""
import numpy as np
import benchmarks as B
from dea import dea
from orcamento import ContaAvaliacoes, ORCAMENTO

FUNCS = ["F1", "F5", "F8", "F14", "F17", "F20"]   # unimodal, Rosenbrock, multimodal, dim. fixa, limites assimetricos
ORC = 5000
falhas = 0


def confere(cond, msg):
    global falhas
    print(("  ok    " if cond else "  FALHA ") + msg)
    falhas += not cond


for name in FUNCS:
    fn, lb, ub, dim = B.FUNCS[name]
    lo = np.broadcast_to(np.asarray(lb, float), (dim,)); hi = np.broadcast_to(np.asarray(ub, float), (dim,))
    print(name)
    fora = []

    def f_vigiada(x):
        if np.any(x < lo) or np.any(x > hi):
            fora.append(x.copy())
        return fn(x)

    cont = ContaAvaliacoes(f_vigiada, ORC)
    fb, xb, st = dea(cont, lb, ub, dim, max_evals=ORC, rng=np.random.default_rng(1))
    confere(cont.n == ORC == st["avaliacoes"], f"orcamento exato ({cont.n} de {ORC})")
    confere(not fora, "todos os pontos dentro dos limites")
    c = cont.curva(np.arange(1, ORC + 1))
    confere(np.all(np.diff(c[~np.isnan(c)]) <= 0), "curva de convergencia nunca piora")
    confere(np.isclose(fb, fn(xb)), "f(xbest) == fbest")
    fb2, xb2, _ = dea(fn, lb, ub, dim, max_evals=ORC, rng=np.random.default_rng(1))
    confere(fb == fb2 and np.array_equal(xb, xb2), "mesma semente -> mesmo resultado")

    if name == "F14":   # orcamento completo uma vez
        cont = ContaAvaliacoes(fn)
        fb, _, st = dea(cont, lb, ub, dim, rng=np.random.default_rng(3))
        confere(cont.n == ORCAMENTO and fb == cont.melhor,
                f"orcamento completo: {cont.n} avaliacoes, fbest = {fb:.6f}, {st['geracoes']} geracoes")

print("\nTodos os testes passaram." if falhas == 0 else f"\n{falhas} teste(s) falharam.")
