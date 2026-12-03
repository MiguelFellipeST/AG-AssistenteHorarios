#pacotes
import matplotlib.pyplot as plt
import ag_horarios as ag

#parametros
N_EXECUCOES = 30
TAXAS_MUTACAO = [0.001, 0.005, 0.01, 0.02]


#funcoes
def mediaPorGeracao (historicos):
    #media das execucoes em cada geracao
    return [sum(h[g] for h in historicos) / len(historicos) for g in range (ag.N_GERACOES)]


def mostrarResumo (nome, finais):
    #melhor, mediana, pior, media e desvio padrao
    n = len(finais)
    ordenados = sorted(finais)
    if n % 2 == 1:
        mediana = ordenados[n // 2]
    else:
        mediana = (ordenados[n // 2 - 1] + ordenados[n // 2]) / 2
    media = sum(finais) / n
    desvio = (sum((x - media) ** 2 for x in finais) / (n - 1)) ** 0.5
    print(f"{nome:22s} melhor {min(finais):6.1f}  mediana {mediana:6.1f}  "
          f"pior {max(finais):6.1f}  media {media:6.1f} +- {desvio:4.1f}")


#experimento
#AG com cada taxa de mutacao
historicos_melhor = {}
historicos_media = {}
for taxa in TAXAS_MUTACAO:
    ag.TAXA_MUTACAO = taxa
    historicos_melhor[taxa] = []
    historicos_media[taxa] = []
    for semente in range (1, N_EXECUCOES + 1):
        melhor, hist_melhor, hist_media = ag.executarAG(semente)
        historicos_melhor[taxa].append(hist_melhor)
        historicos_media[taxa].append(hist_media)
        print(f"mutacao {taxa}, semente {semente}: fitness {hist_melhor[-1]:.1f}")
ag.TAXA_MUTACAO = 0.005

#AG com a versao 1 da avaliacao
pesos_v2 = (ag.PESO_REGULARIDADE, ag.PESO_SONO_FORA, ag.PESO_TROCAS)
ag.PESO_REGULARIDADE, ag.PESO_SONO_FORA, ag.PESO_TROCAS = 0, 0, 0
finais_v1 = []
for semente in range (1, N_EXECUCOES + 1):
    melhor, hist_melhor, hist_media = ag.executarAG(semente)
    finais_v1.append(hist_melhor[-1])
ag.PESO_REGULARIDADE, ag.PESO_SONO_FORA, ag.PESO_TROCAS = pesos_v2

#busca aleatoria
finais_aleatoria = []
for semente in range (1, N_EXECUCOES + 1):
    melhor = ag.buscaAleatoria(semente)
    finais_aleatoria.append(ag.avaliarIndividuo(melhor))

#tabelas
print()
mostrarResumo("AG (padrao)", [h[-1] for h in historicos_melhor[0.005]])
mostrarResumo("AG versao 1", finais_v1)
mostrarResumo("Busca aleatoria", finais_aleatoria)
for taxa in TAXAS_MUTACAO:
    mostrarResumo(f"Mutacao {taxa}", [h[-1] for h in historicos_melhor[taxa]])

#graficos
geracoes = range (1, ag.N_GERACOES + 1)

#convergencia do AG
plt.figure(figsize=(3.5, 2.4))
plt.plot(geracoes, mediaPorGeracao(historicos_melhor[0.005]), label="Melhor indivíduo")
plt.plot(geracoes, mediaPorGeracao(historicos_media[0.005]), "--", label="Média da população")
plt.xlabel("Geração")
plt.ylabel("Fitness (penalidade)")
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("figuras/convergencia.pdf")
plt.savefig("figuras/convergencia.png", dpi=300)

#efeito da taxa de mutacao
plt.figure(figsize=(3.5, 2.4))
for taxa in TAXAS_MUTACAO:
    plt.plot(geracoes, mediaPorGeracao(historicos_melhor[taxa]), label=f"$p_m$ = {str(taxa).replace('.', ',')}")
plt.xlabel("Geração")
plt.ylabel("Melhor fitness (média)")
plt.ylim(0, 150)
plt.grid(True, alpha=0.3)
plt.legend()
plt.tight_layout()
plt.savefig("figuras/mutacao.pdf")
plt.savefig("figuras/mutacao.png", dpi=300)
plt.show()
