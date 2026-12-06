# Teoria da Computação, Linguagens e Compiladores

Disciplina do 4º período do Bacharelado em Ciência da Computação da UNIFAL-MG. Contém o trabalho final: um compilador para uma linguagem imperativa simples que gera código para a Máquina Virtual Simples (MVS).

![C](https://img.shields.io/badge/C-00599C?style=for-the-badge&logo=c&logoColor=white) ![Flex/Bison](https://img.shields.io/badge/Flex%2FBison-4B5563?style=for-the-badge)

## Conteúdo

| Arquivo | Descrição |
|---|---|
| `lexico.l` | Analisador léxico (Flex) |
| `sintatico.y` | Analisador sintático e geração de código (Bison) |
| `tree.c` | Construção e manipulação da árvore sintática |
| `utils.c` | Funções auxiliares |
| `mvs.c` | Simulador da MVS, que executa o código gerado |
| `teste1.simples` | Programa de exemplo na linguagem-fonte |
| [trabalho.pdf](./trabalho.pdf) | Enunciado |

## Funcionamento

O compilador lê um programa `.simples` (variáveis inteiras, condicionais e laços), faz as análises léxica e sintática e gera código para a MVS, uma máquina de pilha com instruções como `CRVG`, `SOMA`, `DSVF` e `ESCR`. O simulador `mvs.c` executa esse código.

## Como executar

```bash
make                        # gera o compilador ./simples
./simples teste1.simples    # gera teste1.mvs (e a árvore sintática em .dot/.svg)
gcc mvs.c -o mvs
./mvs teste1.mvs            # executa o programa na MVS
```

`make limpa` remove os arquivos gerados.

## Autor

Jeann Victor — [github.com/JeannVictor](https://github.com/JeannVictor)

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](./LICENSE).
