"""Orcamento comum de avaliacoes da funcao objetivo.

Os dois algoritmos sao comparados pelo numero de avaliacoes de f(x), e nao pelo
numero de iteracoes: uma iteracao do CBOA avalia f varias vezes por agente
(chefs 2x, estudantes 3x), entao contar iteracoes favoreceria quem avalia mais.
"""
import numpy as np


def avaliacoes_cboa(n_agents=30, max_iter=1000):
    """Numero exato de avaliacoes feitas por cboa() (independe da funcao e da semente)."""
    total = n_agents                                   # populacao inicial
    for t in range(1, max_iter + 1):
        n_c = max(1, int(np.floor(0.2 * n_agents * (1 - t / max_iter) + 0.5)))
        total += 2 * n_c + 3 * (n_agents - n_c)        # fase 1 (chefs) + fase 2 (estudantes)
    return total


# Orcamento usado no experimento: o mesmo que o CBOA gasta na configuracao do artigo
ORCAMENTO = avaliacoes_cboa(30, 1000)                  # = 86948


class ContaAvaliacoes:
    """Envolve a funcao objetivo, conta as chamadas e registra a convergencia.

    `trajeto` guarda (avaliacao, melhor valor) cada vez que o melhor valor ja visto melhora.
    Como e medido "por fora" do algoritmo, a curva de convergencia sai no mesmo eixo
    (avaliacoes) para o CBOA e para a DE adaptativa, sem mexer no codigo de nenhum dos dois.
    """

    def __init__(self, fn, max_evals=ORCAMENTO):
        self.fn, self.max_evals, self.n = fn, max_evals, 0
        self.melhor, self.trajeto = np.inf, []

    def __call__(self, x):
        self.n += 1
        f = self.fn(x)
        if f < self.melhor:
            self.melhor = f
            self.trajeto.append((self.n, f))
        return f

    def curva(self, pontos):
        """Melhor valor ja visto em cada numero de avaliacoes de `pontos` (crescente)."""
        ns = np.array([n for n, _ in self.trajeto]); fs = np.array([f for _, f in self.trajeto])
        idx = np.searchsorted(ns, pontos, side="right") - 1
        return np.where(idx >= 0, fs[np.maximum(idx, 0)], np.nan)

    @property
    def restantes(self):
        return self.max_evals - self.n

    @property
    def esgotado(self):
        return self.n >= self.max_evals
