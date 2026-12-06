"""Conjuntos de instancias do trabalho.

Teste (experimento final, Passo 5):
  - "F1".."F23": as 23 funcoes originais do artigo (n = 30 em F1-F13).
  - "F1s".."F13s": as mesmas funcoes com o otimo deslocado, f(x - s), n = 30
    (em F8s o deslocamento e pequeno, |s_j| <= 70, pelo motivo explicado abaixo).
Ajuste de parametros (Passo 4), SEPARADO do teste (aula 23, slide 17):
  - "A1".."A13": F1-F13 em n = 30, deslocadas com OUTRA semente (777), orcamento completo.
  - Em A8 (Schwefel) o deslocamento e pequeno, |s_j| <= 70: o otimo (420,97 por coordenada) fica perto
    da borda, e um deslocamento maior o jogaria para fora da caixa [-500, 500].
    Mesmo assim, f(x - s) avalia a Schwefel um pouco fora de [-500, 500], onde ha valores menores:
    o otimo de F8s/A8 NAO e -12569,5 (e desconhecido).
  O ajuste usa n = 30, igual ao teste: em n = 10 as instancias ficam faceis demais e todas as
  configuracoes empatam.

Cada instancia e uma tupla (fn, lb, ub, dim). O deslocamento s e sorteado dentro de 30% da
caixa, entao o otimo continua dentro do dominio.
"""
import numpy as np
import benchmarks as B
from orcamento import ORCAMENTO

ESCALAVEIS = [f"F{k}" for k in range(1, 14)]
SEMENTE_TESTE, SEMENTE_AJUSTE = 2026, 777
DIM_AJUSTE = 30
ORCAMENTO_AJUSTE = ORCAMENTO
DESLOC_MAX_F8 = 70.0


class Deslocada:
    """f(x - s): mesma funcao, otimo movido de x* para x* + s. (Classe para poder ir para outros processos.)"""

    def __init__(self, fn, s):
        self.fn, self.s = fn, s

    def __call__(self, x):
        return self.fn(x - self.s)


def _deslocamentos(semente, dim):
    rng = np.random.default_rng(semente)
    out = {}
    for nome in ESCALAVEIS:          # sorteia sempre na mesma ordem: reprodutivel
        _, lb, ub, _ = B.FUNCS[nome]
        out[nome] = rng.uniform(0.3 * lb, 0.3 * ub, dim)
    return out


def instancias_teste():
    inst = {nome: B.FUNCS[nome] for nome in B.FUNCS}
    s = _deslocamentos(SEMENTE_TESTE, 30)
    s["F8"] = np.random.default_rng(SEMENTE_TESTE + 8).uniform(-DESLOC_MAX_F8, DESLOC_MAX_F8, 30)
    for nome in ESCALAVEIS:
        fn, lb, ub, dim = B.FUNCS[nome]
        inst[nome + "s"] = (Deslocada(fn, s[nome]), lb, ub, dim)
    return inst


def instancias_ajuste():
    inst = {}
    s = _deslocamentos(SEMENTE_AJUSTE, DIM_AJUSTE)
    s["F8"] = np.random.default_rng(SEMENTE_AJUSTE + 8).uniform(-DESLOC_MAX_F8, DESLOC_MAX_F8, DIM_AJUSTE)
    for nome in ESCALAVEIS:
        fn, lb, ub, _ = B.FUNCS[nome]
        inst["A" + nome[1:]] = (Deslocada(fn, s[nome]), lb, ub, DIM_AJUSTE)
    return inst
