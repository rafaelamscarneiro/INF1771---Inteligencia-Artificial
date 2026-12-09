import heapq

DIREITA = {
    'north': 'east',
    'east': 'south',
    'south': 'west',
    'west': 'north'
}

ESQUERDA = {
    'north': 'west',
    'west': 'south',
    'south': 'east',
    'east': 'north'
}

DESLOCAMENTO = {
    'north': (0, -1),
    'south': (0, 1),
    'east': (1, 0),
    'west': (-1, 0)
}


def heuristica(atual, destino):
    return abs(atual[0] - destino[0]) + abs(atual[1] - destino[1])


def possiveis_sucessores(atual, seguros):
    x, y, orientacao = atual
    sucessores = []
    dx, dy = DESLOCAMENTO[orientacao]
    nova_pos = (x+dx, y+dy)
    if nova_pos in seguros:
        sucessores.append((x+dx, y+dy, orientacao))
    sucessores.append((x, y, DIREITA[orientacao]))
    sucessores.append((x, y, ESQUERDA[orientacao]))
    return sucessores


def a_star(origem, destino, seguros):
    open_list = []
    heapq.heappush(open_list, (heuristica(origem, destino), origem))
    closed_list = []
    g = {origem: 0}
    predecessors = {origem: None}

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
            if suc not in g or new_g < g[suc]:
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
