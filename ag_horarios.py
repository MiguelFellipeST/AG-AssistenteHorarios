#pacotes
import random
import matplotlib.pyplot as plt

#parametros
#parametros do AG
TAM_POPULACAO = 200
N_GERACOES = 300
K_TORNEIO = 5
TAXA_CROSSOVER = 0.6
TAXA_MUTACAO = 0.005
N_ELITE = 4

#teste
SEMENTE = 1                #mesma semente gera o mesmo resultado
METODO = "ag"              #"ag" ou "aleatoria"
VERSAO_AVALIACAO = 2       #1 desliga as penalidades de refinamento

#representacao do individuo
SONO, AULA, ESTUDO, LAZER, LIVRE = 0, 1, 2, 3, 4
LETRAS = ["S", "A", "E", "L", "."]
DIAS = ["Seg", "Ter", "Qua", "Qui", "Sex", "Sab", "Dom"]

#atividades dos bits: 00 sono, 01 estudo, 10 lazer, 11 livre
ATIVIDADES_LIVRES = [SONO, ESTUDO, LAZER, LIVRE]

#168 horas na semana, 2 bits por hora
N_HORAS = 7 * 24
BITS_POR_HORA = 2
TAM_INDIVIDUO = N_HORAS * BITS_POR_HORA

#grade de aulas (dia, inicio, fim), dia 0 e segunda
GRADE_AULAS = [
    (0, 7, 11), (0, 13, 15),     #segunda
    (1, 7, 9),  (1, 13, 17),     #terca
    (2, 7, 11),                  #quarta
    (3, 9, 11), (3, 13, 17),     #quinta
    (4, 7, 11),                  #sexta
]

EH_AULA = [False] * N_HORAS
for dia, inicio, fim in GRADE_AULAS:
    for hora_do_dia in range (inicio, fim):
        EH_AULA[dia * 24 + hora_do_dia] = True

#meta de estudo igual as horas de aula
META_ESTUDO = sum(EH_AULA)

#avaliacao (quanto menor, melhor)
SONO_MIN, SONO_MAX = 7, 9
INICIO_NOITE = 18                  #a noite vai das 18h ate as 12h
DURACAO_NOITE = 18
MAX_HORAS_MENTAIS = 4
META_LAZER = 20

PESO_SONO_QTD = 3
PESO_SONO_PICADO = 4
PESO_ACORDAR = 5
PESO_SOBRECARGA = 2
PESO_META_ESTUDO = 1
PESO_MADRUGADA = 2
PESO_LAZER_MIN = 2
PESO_META_LAZER = 1

#penalidades de refinamento (versao 2)
PESO_REGULARIDADE = 2
PESO_SONO_FORA = 2
PESO_TROCAS = 0.2
if VERSAO_AVALIACAO == 1:
    PESO_REGULARIDADE, PESO_SONO_FORA, PESO_TROCAS = 0, 0, 0

#funcoes
def decodificarIndividuo (individuo):
    #converte os 336 bits na rotina da semana
    rotina = []
    for hora in range (N_HORAS):
        primeiro_bit = hora * BITS_POR_HORA
        bits_hora = individuo[primeiro_bit:(primeiro_bit + BITS_POR_HORA)]

        #horas de aula sao fixas
        if EH_AULA[hora]:
            rotina.append(AULA)
            continue

        #binario para decimal
        codigo = 0
        for bit in bits_hora:
            codigo = codigo * 2 + bit
        rotina.append(ATIVIDADES_LIVRES[codigo])
    return rotina


def avaliarRotina (rotina):
    #soma ponderada das penalidades
    p = {}

    #sono
    horas_sono = []
    inicio_sono = []
    for noite in range (7):
        inicio = (noite * 24 - 24 + INICIO_NOITE) % N_HORAS
        horas = 0
        for k in range (DURACAO_NOITE):
            if rotina[(inicio + k) % N_HORAS] == SONO:
                if horas == 0:
                    inicio_sono.append(k)
                horas += 1
        horas_sono.append(horas)

    p["sono_qtd"] = sum(max(0, SONO_MIN - h) ** 2 + max(0, h - SONO_MAX) ** 2 for h in horas_sono)

    blocos = sum(1 for h in range (N_HORAS) if rotina[h] == SONO and rotina[h - 1] != SONO)
    p["sono_picado"] = max(0, blocos - 7)

    p["regularidade"] = max(inicio_sono) - min(inicio_sono) if inicio_sono else DURACAO_NOITE

    p["sono_fora"] = sum(1 for h in range (N_HORAS) if rotina[h] == SONO and 10 <= h % 24 < 22)

    #aulas
    p["acordar"] = sum(1 for h in range (N_HORAS)
                       if EH_AULA[h] and not EH_AULA[h - 1] and rotina[h - 1] == SONO)

    inicio = 0
    while rotina[inicio] in (AULA, ESTUDO):
        inicio += 1
    seguidas = 0
    p["sobrecarga"] = 0
    for k in range (N_HORAS):
        if rotina[(inicio + k) % N_HORAS] in (AULA, ESTUDO):
            seguidas += 1
            if seguidas > MAX_HORAS_MENTAIS:
                p["sobrecarga"] += 1
        else:
            seguidas = 0

    #estudo
    p["meta_estudo"] = abs(rotina.count(ESTUDO) - META_ESTUDO)
    p["madrugada"] = sum(1 for h in range (N_HORAS)
                         if rotina[h] == ESTUDO and (h % 24 >= 23 or h % 24 < 6))

    #lazer
    p["lazer_min"] = sum(1 for d in range (7) if LAZER not in rotina[d * 24:(d + 1) * 24])
    p["meta_lazer"] = abs(rotina.count(LAZER) - META_LAZER)

    #organizacao
    p["trocas"] = sum(1 for h in range (N_HORAS) if rotina[h] != rotina[h - 1])

    fitness = (PESO_SONO_QTD * p["sono_qtd"] + PESO_SONO_PICADO * p["sono_picado"]
             + PESO_ACORDAR * p["acordar"] + PESO_SOBRECARGA * p["sobrecarga"]
             + PESO_META_ESTUDO * p["meta_estudo"] + PESO_MADRUGADA * p["madrugada"]
             + PESO_LAZER_MIN * p["lazer_min"] + PESO_META_LAZER * p["meta_lazer"]
             + PESO_REGULARIDADE * p["regularidade"] + PESO_SONO_FORA * p["sono_fora"]
             + PESO_TROCAS * p["trocas"])
    return fitness, p, horas_sono


def avaliarIndividuo (individuo):
    fitness, penalidades, horas_sono = avaliarRotina(decodificarIndividuo(individuo))
    return fitness


def torneio (populacao, fitnesses):
    #etapa 4: selecao por torneio
    vencedor = random.randint(0, TAM_POPULACAO - 1)
    for _ in range (K_TORNEIO - 1):
        rival = random.randint(0, TAM_POPULACAO - 1)
        if fitnesses[rival] < fitnesses[vencedor]:
            vencedor = rival
    return populacao[vencedor]


def crossover (pai1, pai2):
    #etapa 5: crossover de um ponto
    if random.random() < TAXA_CROSSOVER:
        corte = random.randint(1, TAM_INDIVIDUO - 1)
        return pai1[:corte] + pai2[corte:]
    return pai1[:]


def mutacao (filho):
    #etapa 6: inverte cada bit com probabilidade TAXA_MUTACAO
    for i in range (TAM_INDIVIDUO):
        if random.random() < TAXA_MUTACAO:
            filho[i] = 1 - filho[i]
    return filho


def executarAG (semente, mostrar_progresso=False):
    random.seed(semente)

    #etapa 1: populacao inicial
    populacao = []
    for _ in range (TAM_POPULACAO):
        populacao.append([random.randint(0, 1) for _ in range (TAM_INDIVIDUO)])

    historico_melhor = []
    historico_media = []
    for geracao in range (1, N_GERACOES + 1):
        #etapa 2: avaliacao
        fitnesses = [avaliarIndividuo(individuo) for individuo in populacao]
        i_melhor = fitnesses.index(min(fitnesses))
        melhor = populacao[i_melhor]
        historico_melhor.append(fitnesses[i_melhor])
        historico_media.append(sum(fitnesses) / TAM_POPULACAO)
        if mostrar_progresso and (geracao == 1 or geracao % 25 == 0):
            print(f"geracao {geracao:3d}: melhor = {historico_melhor[-1]:6.1f}   media = {historico_media[-1]:7.1f}")
        if geracao == N_GERACOES:
            break

        #etapa 3: elitismo
        pares = sorted((fitnesses[i], i) for i in range (TAM_POPULACAO))
        nova_populacao = [populacao[pares[k][1]][:] for k in range (N_ELITE)]

        #etapas 4, 5 e 6: novos filhos
        while len(nova_populacao) < TAM_POPULACAO:
            pai1 = torneio(populacao, fitnesses)
            pai2 = torneio(populacao, fitnesses)
            nova_populacao.append(mutacao(crossover(pai1, pai2)))
        populacao = nova_populacao

    return melhor, historico_melhor, historico_media


def buscaAleatoria (semente):
    #mesmo numero de avaliacoes do AG
    random.seed(semente)
    melhor, melhor_fitness = None, None
    for _ in range (TAM_POPULACAO * N_GERACOES):
        individuo = [random.randint(0, 1) for _ in range (TAM_INDIVIDUO)]
        fitness = avaliarIndividuo(individuo)
        if melhor_fitness is None or fitness < melhor_fitness:
            melhor, melhor_fitness = individuo, fitness
    return melhor


#experimento
if __name__ == "__main__":
    print("horas de aula:", META_ESTUDO, "| individuo:", TAM_INDIVIDUO, "bits | semente:", SEMENTE,
          "| metodo:", METODO, "| avaliacao: versao", VERSAO_AVALIACAO)

    if METODO == "aleatoria":
        melhor = buscaAleatoria(SEMENTE)
    else:
        melhor, historico_melhor, historico_media = executarAG(SEMENTE, mostrar_progresso=True)

    #resultado
    rotina = decodificarIndividuo(melhor)
    fitness, penalidades, horas_sono = avaliarRotina(rotina)
    print("\nMELHOR ROTINA - fitness =", round(fitness, 1))
    print("hora  " + "  ".join(DIAS))
    for hora_do_dia in range (24):
        print(f"{hora_do_dia:02d}h  " + "".join(" " + LETRAS[rotina[d * 24 + hora_do_dia]] + "   " for d in range (7)))
    print("penalidades:", penalidades)
    print("sono por noite:", horas_sono)

    #grafico de convergencia
    if METODO == "ag":
        plt.plot(range (1, N_GERACOES + 1), historico_melhor, label="Melhor indivíduo")
        plt.plot(range (1, N_GERACOES + 1), historico_media, "--", label="Média da população")
        plt.xlabel("Geração")
        plt.ylabel("Fitness (penalidade)")
        plt.title(f"Convergência do AG (semente {SEMENTE})")
        plt.legend()
        plt.show()
