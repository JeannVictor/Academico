# Sistemas Operacionais

Disciplina do 4º período do Bacharelado em Ciência da Computação da UNIFAL-MG. Contém o trabalho final: um simulador do sistema de arquivos FAT (*File Allocation Table*), que usa listas encadeadas para representar a alocação de setores em disco.

![C](https://img.shields.io/badge/C-00599C?style=for-the-badge&logo=c&logoColor=white)

## Conteúdo

| Arquivo | Descrição |
|---|---|
| `main.c` | Programa principal e interface de comandos |
| `fat.c`, `fat.h` | Estruturas e operações do sistema de arquivos |
| `makefile` | Compilação |
| [trabalho_fat.pdf](./trabalho_fat.pdf) | Enunciado |

## Como executar

```bash
make
./fat_simulator
```

| Comando | Ação |
|---|---|
| `G` | Gravar um arquivo |
| `D` | Apagar um arquivo |
| `A` | Mostrar o conteúdo de um arquivo |
| `M` | Mostrar as estruturas do sistema |
| `C` | Desfragmentar o disco |
| `H` | Ajuda |
| `F` | Sair |

## Autores

Jeann Victor Batista, Nicolas Rodrigues Teixeira de Oliveira e Thallysson. Professor: Romário.

## Autor

Jeann Victor — [github.com/JeannVictor](https://github.com/JeannVictor)

## Licença

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](./LICENSE).
