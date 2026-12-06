"""Evolucao Diferencial Adaptativa (DEA), no estilo do JADE (Zhang & Sanderson, 2009), sem arquivo externo.

Em relacao a DE classica da aula 19 (DE/rand/1 com F e CR fixos), muda duas coisas:
  1. Mutacao current-to-pbest/1: v = x_i + F (x_pbest - x_i) + F (x_r1 - x_r2),
     com x_pbest sorteado entre os 10% melhores da populacao.
  2. F e CR adaptativos: cada individuo sorteia os seus (F ~ Cauchy(mu_F, 0,1), CR ~ Normal(mu_CR, 0,1));
     ao fim da geracao, mu_F e mu_CR se aproximam dos valores que geraram melhorias.
O resto e a DE classica: cruzamento binomial e selecao gulosa um a um.
O laco para pelo numero de avaliacoes de f (orcamento comum com o CBOA).
"""
import numpy as np
from orcamento import ORCAMENTO


def dea(fitness, lb, ub, dim, max_evals=ORCAMENTO, pop=75, p_best=0.1, c=0.1, rng=None):
    """Minimiza `fitness` em [lb, ub]^dim usando no maximo `max_evals` avaliacoes.

    pop     tamanho da populacao (75, escolhido no ajuste: src/ajuste.py)
    p_best  fracao dos melhores de onde sai o x_pbest (0,1, escolhido no ajuste)
    c       taxa de aprendizado de mu_F e mu_CR (0,1, valor recomendado pelo JADE)
    Retorna (melhor valor, melhor x, estatisticas da execucao).
    """
    rng = np.random.default_rng() if rng is None else rng
    lb = np.broadcast_to(np.asarray(lb, dtype=float), (dim,)).copy()
    ub = np.broadcast_to(np.asarray(ub, dtype=float), (dim,)).copy()

    # ---------------------------------------------------------------- inicializacao
    X = lb + rng.random((pop, dim)) * (ub - lb)
    fit = np.array([fitness(x) for x in X])
    n = pop                                  # avaliacoes gastas
    mu_F, mu_CR = 0.5, 0.5
    n_top = max(2, int(round(p_best * pop)))
    geracoes = 0

    while n < max_evals:
        S_F, S_CR = [], []                   # parametros que deram certo nesta geracao
        top = np.argsort(fit)[:n_top]        # indices dos p_best% melhores

        for i in range(pop):
            if n >= max_evals:
                break
            # parametros do individuo
            CR = min(1.0, max(0.0, rng.normal(mu_CR, 0.1)))
            F = 0.0
            while F <= 0.0:                  # Cauchy pode dar negativo: sorteia de novo
                F = mu_F + 0.1 * rng.standard_cauchy()
            F = min(F, 1.0)

            # mutacao current-to-pbest/1
            pbest = X[rng.choice(top)]
            r1, r2 = rng.choice(pop - 1, 2, replace=False)
            r1 += r1 >= i                    # r1 e r2 diferentes de i
            r2 += r2 >= i
            v = X[i] + F * (pbest - X[i]) + F * (X[r1] - X[r2])
            # coordenada fora dos limites: meio do caminho entre o pai e a borda
            v = np.where(v < lb, (lb + X[i]) / 2, np.where(v > ub, (ub + X[i]) / 2, v))

            # cruzamento binomial (j_rand garante ao menos uma coordenada do doador)
            mask = rng.random(dim) < CR
            mask[rng.integers(dim)] = True
            u = np.where(mask, v, X[i])

            # selecao gulosa um a um
            fu = fitness(u)
            n += 1
            if fu <= fit[i]:
                if fu < fit[i]:              # so melhoria estrita "ensina" os parametros
                    S_F.append(F); S_CR.append(CR)
                X[i], fit[i] = u, fu

        # adaptacao: media aritmetica para CR, media de Lehmer para F (favorece F maiores)
        if S_F:
            S_F = np.array(S_F)
            mu_CR = (1 - c) * mu_CR + c * np.mean(S_CR)
            mu_F = (1 - c) * mu_F + c * np.sum(S_F ** 2) / np.sum(S_F)
        geracoes += 1

    ib = int(np.argmin(fit))
    return fit[ib], X[ib].copy(), dict(avaliacoes=n, geracoes=geracoes, mu_F=mu_F, mu_CR=mu_CR)
