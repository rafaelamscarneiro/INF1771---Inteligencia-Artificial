'''
Rafaela Maria Souza Carneiro (201143)
'''

COLUNAS = 150
LINHAS = 42

TERRENOS = {".", "R", "F", "A", "M"}
CUSTO_TERRENO = {
    ".": 1,
    "R": 5,
    "F": 15,
    "A": 30,
    "M": 200
}
Ginasios = {
    "2", "3", "4", "5", "6", "7", "8", "9",
    "B", "C", "D", "E", "G", "H", "I", "J",
    "K", "L", "N", "O", "P", "Q", "S", "T"
}
DIFICULDADE_GINASIOS = {
    "2": 35, "3": 40, "4": 45, "5": 50, "6": 55, "7": 60, "8": 65, "9": 70,
    "B": 75, "C": 80, "D": 85, "E": 90, "G": 95, "H": 100, "I": 110, "J": 120,
    "K": 130, "L": 140, "N": 150, "O": 155, "P": 160, "Q": 165, "S": 170, "T": 180
}
SIMBOLOS_VALIDOS = TERRENOS | Ginasios | {"1", "U"}

POKEMONS = {
    "Pikachu": [1.5, 6],
    "Bulbassauro": [1.4, 6],
    "Rattata": [1.3, 6],
    "Caterpie": [1.2, 6],
    "Weedle": [1.1, 6],
}

def carregar_mapa(nome_arquivo):
    with open(nome_arquivo, "r", encoding="utf-8") as arquivo:
        linhas = arquivo.readlines()
    mapa = []
    for linha in linhas:
        linha = linha.strip()
        if linha:
            mapa.append(list(linha))
    return mapa

def validar_mapa(mapa):
    if len(mapa) != LINHAS:
        raise ValueError("Dimensoes incorretas")
    for linha in mapa:
        if len(linha) != COLUNAS:
            raise ValueError("Dimensoes incorretas.")
        for simbolo in linha:
            if simbolo not in SIMBOLOS_VALIDOS:
                raise ValueError(
                    f"Simbolo invalido: {simbolo}"
                )
    todos_simbolos = [ simbolo for linha in mapa for simbolo in linha ]
    if todos_simbolos.count("1") != 1:
        raise ValueError("Origem deve fazer parte do mapa")
    if todos_simbolos.count("U") != 1:
        raise ValueError("Destino deve fazer parte do mapa")
    for ginasio in Ginasios:
        if todos_simbolos.count(ginasio) != 1:
            raise ValueError(f"{ginasio} invalido ou repetido")
    return True

def get_origem(mapa):
    for i in range(42):
        for j in range(150):
            if mapa[i][j] == "1":
                origem = (i, j)
                return origem

def get_destino(mapa):
    for i in range(42):
        for j in range(150):
            if mapa[i][j] == "U":
                destino = (i, j)
                return destino

def get_ginasios(mapa):
    coordenadas = []
    for i in range(42):
            for j in range(150):
                if mapa[i][j] in Ginasios:
                    coordenadas.append((i, j))
    return coordenadas

if __name__ == "__main__":
    mapa = carregar_mapa("mapa.txt")
    validar_mapa(mapa)
    origem = get_origem(mapa)
    destino = get_destino(mapa)
    ginasios = get_ginasios(mapa)
    print(f"Coordenadas da origem: {origem}")
    print(f"Coordenadas do destino: {destino}")
    print(f"Coordenadas dos ginásios: {ginasios}")
