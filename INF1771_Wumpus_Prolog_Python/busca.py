# distancia de manhattan
import heapq

DIREITA = {
    'norte': 'leste',
    'leste': 'sul',
    'sul': 'oeste',
    'oeste': 'norte'
}

ESQUERDA = {
    'norte': 'oeste',
    'oeste': 'sul',
    'sul': 'leste',
    'leste': 'norte'
}
DESLOCAMENTO = {
    'norte': (0, 1),
    'sul': (0, -1),
    'leste': (1, 0),
    'oeste': (-1, 0)
}


def heuristica(atual, destino):
    return abs(atual[0] - destino[0]) + abs(atual[1] - destino[1])

def possiveis_sucessores(atual, seguros):
    # x, y = atual
    # adjacentes = [
    #     (x+1, y),
    #     (x-1, y),
    #     (x, y+1),
    #     (x, y-1),
    # ]
    # adj_seguros = [adj for adj in adjacentes if adj in seguros]
    x, y, orientacao = atual
    sucessores = []
    dx, dy = DESLOCAMENTO[orientacao]
    nova_pos = (x+dx, y+dy)
    if nova_pos in seguros:
        sucessores.append((x+dx, y+dy, orientacao))
    sucessores.append((x,y, DIREITA[orientacao]))
    sucessores.append((x,y, ESQUERDA[orientacao]))
    return sucessores

def a_star(origem, destino, seguros):
    open_list = []
    heapq.heappush(open_list, (heuristica(origem, destino), origem)) # elementos no formato [f, coordenadas]
    closed_list = []
    g = {origem: 0} # g: menor custo encontrado até a posicao atual
    predecessors = {origem: None} # a origem nao tem predecessores

    while open_list:
        current_f, current = heapq.heappop(open_list)
        if current in closed_list:
            continue
        if current[:2] == destino:
            return reconstruir_caminho(predecessors, current)
        closed_list.append(current)
        for suc in possiveis_sucessores(current, seguros):
            if suc in closed_list:
                continue
            new_g = g[current] + 1
            if suc not in g or new_g < g[suc]: # estado novo ou caminho melhor ate o atual
                g[suc] = new_g
                predecessors[suc] = current
                h = heuristica(suc, destino)
                f = new_g + h

                heapq.heappush(open_list, (f, suc))
    return None

def reconstruir_caminho(predecessors, estado_final):
    caminho = []
    current = estado_final

    while current is not None:
        caminho.append(current)
        current = predecessors[current]

    caminho.reverse()
    return caminho    

def acao(caminho):
    if caminho is None or len(caminho) < 2:
        return None
    atual = caminho[0]
    prox = caminho[1]
    if atual[:2] != prox[:2]:
        return "andar"
    if DIREITA[atual[2]] == prox[2]:
        return "virar_direita"
    if ESQUERDA[atual[2]] == prox[2]:
        return "virar_esquerda"

    return None

if __name__ == "__main__":
    seguros = [(1,1), (2,1), (3,1)]

    for orientacao in DIREITA:
        caminho = a_star((1,1,orientacao), (3,1), seguros)
        print("Orientacao inicial:", orientacao)
        print("Caminho:", caminho)
        print("Custo:", len(caminho) - 1)
        print()

    print("Destino inacessivel:")
    print(a_star((1,1,'norte'), (4,4), seguros))
