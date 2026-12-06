# Redes de Computadores

Disciplina do 5º período do Bacharelado em Ciência da Computação da UNIFAL-MG. Contém o trabalho final: o protocolo Go-Back-N para transferência confiável de arquivos sobre UDP, com emissor e receptor em processos separados e perdas simuladas.

![Java](https://img.shields.io/badge/Java-ED8B00?style=for-the-badge&logo=openjdk&logoColor=white) ![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white) ![Shell](https://img.shields.io/badge/Shell-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)

## Conteúdo

| Caminho | Descrição |
|---|---|
| `codigo_redes/src/main/java/gbn/` | Código-fonte Java (`Emissor.java`, `Receptor.java`, `PacoteGBN.java`) |
| `codigo_redes/input/` | Imagens usadas como entrada nos testes |
| `codigo_redes/run_tests.sh` | Bateria de testes variando o tamanho da janela (N) e a probabilidade de perda (P); gera `resultados.csv` |
| `codigo_redes/como_executar.txt` | Instruções de compilação e execução manual |
| `testes/generate_plots.py` | Gera os gráficos (`.png`) e as tabelas (`.tex`) a partir dos resultados |

## Documentos

| Arquivo | Descrição |
|---|---|
| [relatorio_tecnico_redes.pdf](./relatorio_tecnico_redes.pdf) | Relatório técnico |
| [trabalho_final_redes.pdf](./trabalho_final_redes.pdf) | Enunciado |

## Como executar

Compilação:

```bash
cd codigo_redes
javac -d bin src/main/java/gbn/*.java
```

Em dois terminais:

```bash
java -cp bin gbn.Receptor
```

```bash
java -cp bin gbn.Emissor input/woman.jpg 127.0.0.1:output/woman.jpg 100 0.1
```

Bateria de testes e gráficos:

```bash
./run_tests.sh woman.jpg
cd ../testes && python generate_plots.py
```

## Autor

Jeann Victor — [github.com/JeannVictor](https://github.com/JeannVictor)

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](./LICENSE).
