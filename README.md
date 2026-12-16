# Assistente de Horários - Trabalho Final - Tópicos Especiais em Inteligência Artificial: Computação Evolutiva e Metaheurísticas

> 🇺🇸 **English summary**
>
> **Schedule Assistant** uses a binary genetic algorithm to turn a student's class timetable into a balanced weekly routine of sleep, study and free time, built for the Evolutionary Computation and Metaheuristics course. It uses a 336-bit chromosome, tournament selection, one-point crossover, bit-flip mutation and elitism. Over 30 runs, the GA reached a median penalty of 30.4, against 243.0 for random search.
>
> **Tech:** Python · Matplotlib

## Descrição do Projeto

Este documento apresenta o Trabalho Final da disciplina de Tópicos Especiais em Inteligência Artificial: Computação Evolutiva e Metaheurísticas, feito por Miguel Fellipe de Souza Teixeira, desenvolvido como parte do curso de Engenharia de Computação do Instituto Federal de Minas Gerais de Bambuí (IFMG-Bambuí).

O sistema desenvolvido é um assistente de horários que, a partir de uma grade de aulas de um estudante, monta uma rotina semanal equilibrada entre sono, aulas, estudo e lazer. Para isso, utiliza um Algoritmo Genético (AG) binário.

## Demonstração

Vídeo de demonstração indisponível no momento (interface ainda será desenvolvida).

## Funcionalidades Principais

- **Representação binária:** cada rotina é um cromossomo de 336 bits, dois para cada hora da semana (sono, estudo, lazer ou livre). As aulas são fixas.
- **Função de avaliação:** soma ponderada de penalidades ligadas ao sono, às aulas, ao estudo, ao lazer e à organização da rotina.
- **Operadores do AG:** elitismo, seleção por torneio, crossover de um ponto e mutação por bit.
- **Comparação com busca aleatória:** executa uma busca aleatória com o mesmo número de avaliações do AG.

## Arquitetura do Sistema

### Componentes Principais

- **ag_horarios.py:** executa o AG, mostra a melhor rotina encontrada e o gráfico de convergência.
- **graficos.py:** repete os experimentos em 30 execuções e gera os gráficos da pasta `figuras/`.

## Resultados

- **AG:** mediana 30,4 (melhor 9,0).
- **Busca aleatória:** mediana 243,0 (melhor 223,8).
- **Taxa de mutação:** a melhor entre as testadas foi 0,01.

![Convergência do AG](figuras/convergencia.png)

![Efeito da taxa de mutação](figuras/mutacao.png)

## Tecnologias Utilizadas

- **Linguagem de Programação:** Python 3.x
- **Gráficos:** Matplotlib

## Instalação e Execução

### 1. Instalação das Dependências

No diretório do projeto, execute:

```bash
pip install -r requirements.txt
```

### 2. Execução

```bash
python ag_horarios.py
```

## Autor

- Miguel Fellipe de Souza Teixeira

---
*Trabalho desenvolvido para a disciplina de Tópicos Especiais em Inteligência Artificial: Computação Evolutiva e Metaheurísticas - IFMG Campus Bambuí, 2026.*
