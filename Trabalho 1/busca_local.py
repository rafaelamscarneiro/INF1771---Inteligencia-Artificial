'''
Rafaela Maria Souza Carneiro (201143)
'''

import random
import copy
import math
import statistics

Ginasios = [
    "2", "3", "4", "5", "6", "7", "8", "9",
    "B", "C", "D", "E", "G", "H", "I", "J",
    "K", "L", "N", "O", "P", "Q", "S", "T"
]
DIFICULDADE_GINASIOS = {
    "2": 35, "3": 40, "4": 45, "5": 50, "6": 55, "7": 60, "8": 65, "9": 70,
    "B": 75, "C": 80, "D": 85, "E": 90, "G": 95, "H": 100, "I": 110, "J": 120,
    "K": 130, "L": 140, "N": 150, "O": 155, "P": 160, "Q": 165, "S": 170, "T": 180
}
POKEMONS = {
    "Pikachu": [1.5, 6],
    "Bulbassauro": [1.4, 6],
    "Rattata": [1.3, 6],
    "Caterpie": [1.2, 6],
    "Weedle": [1.1, 6],
}
def solucao_inicial():
    sol = {
        "Pikachu": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "Bulbassauro": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "Rattata": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "Caterpie": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
        "Weedle": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    }
    return sol

def solucao_valida(solucao):
    flag = 0
    for pokemon in solucao.keys():
        if sum(solucao[pokemon]) > 6:
            return False    # solucao invalida: pokemon possui energia negativa
        if sum(solucao[pokemon]) <= 5:
            flag = 1    # existe pokemon com pelo menos 1 ponto de energia
    if flag == 0:
        return False    # solucao invalida: nenhum Pokemon com energia para chegar ao destino
    for i in range(24):
        soma_participantes = 0
        for participacao in solucao.values():
            soma_participantes += participacao[i]
        if soma_participantes == 0:
            return False
    return True

def gera_sol_inicial_valida():
    sol = solucao_inicial()
    energia = {pokemon: 6 for pokemon in POKEMONS}
    for i in range(len(Ginasios)):
        dispo = [p for p in POKEMONS if energia[p]>=1]
        pokemon = random.choice(dispo)
        sol[pokemon][i]= 1
        energia[pokemon] -= 1
    if solucao_valida(sol):
        return sol
    
def sol_vizinha_add(solucao):
    # caso 1: adiciona um pokemon a uma batalha se as restricoes permitirem
    for tentativa in range(100):
        nova = copy.deepcopy(solucao)
        i = random.randrange(len(Ginasios))
        pokemon = random.choice(list(POKEMONS.keys()))
        if nova[pokemon][i] == 0:
            nova[pokemon][i] = 1
            if solucao_valida(nova):
                return nova

def sol_vizinha_del(solucao):
    #caso 2: remove um pokemon de uma batalha se as restricoes permitirem
    for tentativa in range(100):
        nova = copy.deepcopy(solucao)
        i = random.randrange(len(Ginasios))
        pokemon = random.choice(list(POKEMONS.keys()))
        if nova[pokemon][i] == 1:
            nova[pokemon][i] = 0
            if solucao_valida(nova):
                return nova    

def sol_vizinha_troca(sol):
    # case 3: troca um Pokemon de uma batalha por outro que possa participar
    new_sol = copy.deepcopy(sol)
    index = random.randrange(len(Ginasios))
    participants = [pokemon for pokemon in POKEMONS if new_sol[pokemon][index] == 1]
    non_participants = [pokemon for pokemon in POKEMONS if new_sol[pokemon][index] == 0]
    if len(participants) > 0 and len(non_participants) > 0:
        pokemon_1 = random.choice(participants)
        pokemon_2 = random.choice(non_participants)
        new_sol[pokemon_1][index] = 0
        new_sol[pokemon_2][index] = 1
        if solucao_valida(new_sol):
            return new_sol
    return None

def sol_vizinha_transfere(sol):
    # case 4: transfere um Pokemon de uma batalha para outra, se as restricoes permitirem
    for attempts in range(100):
        new_sol = copy.deepcopy(sol)
        pokemon = random.choice(list(POKEMONS.keys()))
        past_battles = [index for index in range(len(Ginasios)) if new_sol[pokemon][index] == 1]
        future_battles = [index for index in range(len(Ginasios)) if new_sol[pokemon][index] == 0]
        if len(past_battles) > 0 and len(future_battles) > 0:
            past_change = random.choice(past_battles)
            future_change = random.choice(future_battles)
            new_sol[pokemon][past_change] = 0
            new_sol[pokemon][future_change] = 1
            if solucao_valida(new_sol):
                return new_sol
    return None

def neighbor_solution(sol):
    options = [
        sol_vizinha_add,
        sol_vizinha_del,
        sol_vizinha_troca,
        sol_vizinha_transfere        
    ]
    random.shuffle(options)
    for option in options:
        neighbor = option(sol)
        if neighbor is not None:
            return neighbor
    return None


def custo_solucao(solucao):
    custo_total = 0
    for i in range(len(Ginasios)):
        soma_poderes = 0
        for pokemon in solucao.keys():
            participa = solucao[pokemon][i]
            poder = POKEMONS[pokemon][0]
            soma_poderes += participa*poder
        custo = DIFICULDADE_GINASIOS[Ginasios[i]] / soma_poderes
        custo_total += custo
    return custo_total

def simulated_annealing(solucao, temperatura, taxa_resf, iteracoes):
    sol_atual = copy.deepcopy(solucao)
    custo_atual = custo_solucao(sol_atual)
    melhor_sol = copy.deepcopy(sol_atual)
    melhor_custo = custo_atual
    for i in range(iteracoes):
        vizinho = neighbor_solution(sol_atual)
        if vizinho is None:
            continue
        custo_vizinho = custo_solucao(vizinho)
        delta = custo_vizinho - custo_atual

        if delta < 0:
            sol_atual = vizinho
            custo_atual = custo_vizinho
        elif random.random() < math.exp(-delta/temperatura):
            sol_atual = vizinho
            custo_atual = custo_vizinho
        if custo_atual < melhor_custo:
            melhor_sol = copy.deepcopy(sol_atual)
            melhor_custo = custo_atual
        temperatura *= taxa_resf
        if temperatura < 1e-8:
            break
    return melhor_sol, melhor_custo

def experimento_busca_local(execucoes, temperatura, taxa_resf, iteracoes):
    custos = []
    melhor_sol_geral = None
    melhor_custo_geral = float("inf")
    for i in range(execucoes):
        sol_inicial = gera_sol_inicial_valida()
        melhor_sol, melhor_custo = simulated_annealing(
            sol_inicial, 
            temperatura,
            taxa_resf,
            iteracoes
        )
        custos.append(melhor_custo)
        if melhor_custo < melhor_custo_geral:
            melhor_custo_geral = melhor_custo
            melhor_sol_geral = copy.deepcopy(melhor_sol)
        print(f"Execução {i+1:02d}: " f"{melhor_custo:.2f} minutos")

    media = statistics.mean(custos)
    desvio = statistics.stdev(custos) if execucoes > 1 else 0.0
    print("\nResultados dos experimentos:")
    print(f"Execuções: {execucoes}")
    print(f"Melhor custo: {melhor_custo_geral:.2f} minutos")
    print(f"Média: {media:.2f} minutos")
    print(f"Desvio-padrão: {desvio:.2f} minutos")
    print(f"Pior custo: {max(custos):.2f} minutos")

    return melhor_sol_geral, custos

if __name__ == "__main__":
    melhor_solucao, custos = experimento_busca_local(30, 100, 0.95, 10000)