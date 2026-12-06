# Heurísticas e Metaheurísticas

Disciplina do 6º período do Bacharelado em Ciência da Computação da UNIFAL-MG. Reúne as atividades práticas, o trabalho final e o seminário da disciplina: heurísticas construtivas, busca local, meta-heurísticas de trajetória e populacionais, otimização multiobjetivo e avaliação experimental, em Python.

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?style=for-the-badge&logo=numpy&logoColor=white) ![SciPy](https://img.shields.io/badge/SciPy-8CAAE6?style=for-the-badge&logo=scipy&logoColor=white) ![LaTeX](https://img.shields.io/badge/LaTeX-008080?style=for-the-badge&logo=latex&logoColor=white)

## Conteúdo

### [Atividades](./atividades)

Oito atividades sobre o mesmo problema, o **caminho mais longo** entre dois vértices de um grafo. Cada uma acrescenta uma técnica ao código-base do professor (`codigo_base/`, com as instâncias e o gerador de grafos): heurística construtiva, verificação e reparo, busca local, VND/VNS/GRASP, ILS, algoritmo genético, BRKGA e, na atividade 8, NSGA-II com BRKGA para a versão bi-objetivo.

### [Trabalho final](./trabalhos)

Três etapas sobre o **CBOA** (*Chef-Based Optimization Algorithm*, Trojovská e Dehghani, 2022):

| Etapa | Descrição | Documentos |
|---|---|---|
| [parte_1](./trabalhos/parte_1) | Leitura e resumo do artigo original | artigo original, resumo (PDF e LaTeX) |
| [parte_2](./trabalhos/parte_2) | Implementação do CBOA e reprodução dos experimentos do artigo nas 23 funções de benchmark | relatório (PDF e LaTeX), tabelas |
| [parte_3](./trabalhos/parte_3) | Heurística própria (Evolução Diferencial adaptativa, no estilo JADE) comparada estatisticamente com o CBOA sob o mesmo orçamento de avaliações | slides (PDF e LaTeX) |

### [Seminário](./trabalhos/seminario)

Apresentação sobre Otimização por Colônia de Formigas (ACO), com slides em Beamer e os scripts que geram as figuras.

## Como executar

Cada atividade e cada etapa tem um README com os comandos. As dependências da etapa 3 estão em `trabalhos/parte_3/requirements.txt`.

## Autor

Jeann Victor — [github.com/JeannVictor](https://github.com/JeannVictor)

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](./LICENSE).
