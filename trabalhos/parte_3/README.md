# Trabalho Final - Etapa 3: CBOA × Evolução Diferencial adaptativa

Aluno: Jeann Victor Batista
Disciplina: DCE770 - Heurísticas e Metaheurísticas

> Em andamento: entrega em 07/12/2026. Já estão aqui o código, os resultados do experimento e a apresentação.

Comparação entre o CBOA (implementado na [etapa 2](../parte_2/)) e uma heurística própria: uma **Evolução
Diferencial adaptativa (DEA)** no estilo do JADE (Zhang & Sanderson, 2009), sem arquivo externo. Os dois
algoritmos rodam com o **mesmo orçamento de avaliações da função objetivo** (86.948, o que o CBOA gasta com
população 30 e 1000 iterações), em 36 instâncias: as 23 funções originais (F1–F23) e 13 versões deslocadas
(F1s–F13s), que tiram a vantagem de quem converge para a origem. O enunciado está em `etapa3.md`.

## Resultado

Em cada instância, as 51 execuções de cada algoritmo são comparadas com o teste de Mann-Whitney (α = 0,05):
se a diferença é significativa, vence quem tem a menor mediana; senão, empate. No conjunto, o teste de
Wilcoxon pareado compara as medianas por instância.

| Conjunto | DEA melhor | Empates | CBOA melhor | Wilcoxon |
|---|---|---|---|---|
| Originais (23) | 10 | 8 | 5 | p = 0,778 (sem diferença significativa) |
| Deslocadas (13) | 13 | 0 | 0 | p = 0,00024 (diferença significativa) |
| Todas (36) | 23 | 8 | 5 | p = 0,00077 (diferença significativa) |

## Requisitos

- Python 3.10 ou superior
- NumPy, SciPy (testes estatísticos) e Matplotlib (figuras): `pip install -r requirements.txt`

## Execução

Os comandos devem ser executados na pasta onde está este arquivo.

    python src/testa_dea.py        # testes de sanidade da DEA e do contador de avaliações
    python src/ajuste.py           # ajuste de parâmetros da DEA em instâncias separadas das de teste
    python src/experimento.py      # experimento final: 51 execuções por algoritmo e instância
    python src/analise.py          # estatísticas, placar e tabela final

`experimento.py` aceita `--runs`, `--workers` (processos em paralelo), `--algs` e `--inst`.

## Arquivos

- `src/dea.py`: a Evolução Diferencial adaptativa.
- `src/cboa.py` e `src/benchmarks.py`: o CBOA e as funções F1 a F23 da etapa 2.
- `src/instancias.py`: os conjuntos de instâncias (ajuste, originais e deslocadas).
- `src/orcamento.py`: o orçamento comum de avaliações.
- `src/ajuste.py`, `src/experimento.py`, `src/analise.py`: ajuste, experimento e análise estatística.
- `resultados/ajuste/` e `resultados/final/`: execuções, resumo, placar, taxa de sucesso, testes globais e tabela em LaTeX.
- `apresentacao/`: slides em Beamer (`slides.tex` e `slides.pdf`) e os scripts que geram as figuras.
