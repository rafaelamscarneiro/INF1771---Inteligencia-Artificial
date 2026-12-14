#!/usr/bin/env python

"""GameAI.py: INF1771 GameAI File - Where Decisions are made."""
#############################################################
#Copyright 2020 Augusto Baffa
#
#Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
#
#The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
#
#THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
#
#############################################################
__author__      = "Augusto Baffa"
__copyright__   = "Copyright 2020, Rio de janeiro, Brazil"
__license__ = "GPL"
__version__ = "1.0.0"
__email__ = "abaffa@inf.puc-rio.br"
#############################################################

import random
from Map.Position import Position
from enum import Enum
from typing import List, Dict
from busca import a_star, heuristica, DIREITA, DESLOCAMENTO

# <summary>
# Game AI Example
# </summary>
class GameAI():

    player = Position()
    state = "ready"
    dir = "north"
    score = 0
    energy = 0

    def __init__(self):
        self.player = Position()
        self.reiniciar_memoria()

    def reiniciar_memoria(self):
        self.visitados = set()
        self.sem_poco = set()
        self.sem_flash = set()
        self.bloqueados = set()
        self.brisas = set()
        self.pocos = set()
        self.observacoes = None
        self.status_novo = False
        self.tentativa = None
        self.dano_recente = 0        
        
    # <summary>
    # Refresh player status
    # </summary>
    # <param name="x">player position x</param>
    # <param name="y">player position y</param>
    # <param name="dir">player direction</param>
    # <param name="state">player state</param>
    # <param name="score">player score</param>
    # <param name="energy">player energy</param>
    def SetStatus(self, x: int, y: int, dir: str, state: str, score: int, energy: int):
        
        self.SetPlayerPosition(x, y)
        self.dir = dir.lower()

        self.state = state
        self.score = score
        self.energy = energy
        self.status_novo = True


    # <summary>
    # Get list of observable adjacent positions
    # </summary>
    # <returns>List of observable adjacent positions</returns>
    def GetCurrentObservableAdjacentPositions(self) -> List[Position]:
        return self.GetObservableAdjacentPositions(self.player)
        
    def GetObservableAdjacentPositions(self, pos):
        ret = []

        ret.append(Position(pos.x - 1, pos.y))
        ret.append(Position(pos.x + 1, pos.y))
        ret.append(Position(pos.x, pos.y - 1))
        ret.append(Position(pos.x, pos.y + 1))

        return ret


    # <summary>
    # Get list of all adjacent positions (including diagonal)
    # </summary>
    # <returns>List of all adjacent positions (including diagonal)</returns>
    def GetAllAdjacentPositions(self):
    
        ret = []

        ret.append(Position(self.player.x - 1, self.player.y - 1))
        ret.append(Position(self.player.x, self.player.y - 1))
        ret.append(Position(self.player.x + 1, self.player.y - 1))

        ret.append(Position(self.player.x - 1, self.player.y))
        ret.append(Position(self.player.x + 1, self.player.y))

        ret.append(Position(self.player.x - 1, self.player.y + 1))
        ret.append(Position(self.player.x, self.player.y + 1))
        ret.append(Position(self.player.x + 1, self.player.y + 1))

        return ret

    def NextPositionAhead(self, steps):
        ret = None
        if self.dir == "north":
            ret = Position(self.player.x, self.player.y - steps)
        elif self.dir == "east":
            ret = Position(self.player.x + steps, self.player.y)
        elif self.dir == "south":
            ret = Position(self.player.x, self.player.y + steps)
        elif self.dir == "west":
            ret = Position(self.player.x - steps, self.player.y)
        return ret

    # <summary>
    # Get next forward position
    # </summary>
    # <returns>next forward position</returns>
    def NextPosition(self) -> Position:
        return self.NextPositionAhead(1)
        
    def NextPosition(self):
    
        ret = None
        
        if self.dir == "north":
            ret = Position(self.player.x, self.player.y - 1)
                
        elif self.dir == "east":
                ret = Position(self.player.x + 1, self.player.y)
                
        elif self.dir == "south":
                ret = Position(self.player.x, self.player.y + 1)
                
        elif self.dir == "west":
                ret = Position(self.player.x - 1, self.player.y)

        return ret
    

    # <summary>
    # Player position
    # </summary>
    # <returns>player position</returns>
    def GetPlayerPosition(self):
        return Position(self.player.x, self.player.y)


    # <summary>
    # Set player position
    # </summary>
    # <param name="x">x position</param>
    # <param name="y">y position</param>
    def SetPlayerPosition(self, x: int, y: int):
        self.player.x = x
        self.player.y = y
    

    # <summary>
    # Observations received
    # </summary>
    # <param name="o">list of observations</param>
    def GetObservations(self, o):
        obs = {s.strip().lower() for s in o}
        if 'damage' in obs:
            self.dano_recente = 3
        if obs and obs <= {'damage', 'hit'}:
            return
        self.observacoes = obs

    # <summary>
    # No observations received
    # </summary>
    def GetObservationsClean(self):
        self.observacoes = set()

    def vizinhos(self, pos):
        x, y = pos
        adj_pos =  self.GetObservableAdjacentPositions(Position(x,y))
        vizinhos = set()
        for p in adj_pos:
            vizinhos.add((p.x, p.y))
        return vizinhos

    def atualiza_memoria(self, atual, obs):
        adj = self.vizinhos(atual)
        self.visitados.add(atual)
        self.sem_poco.add(atual)
        self.sem_flash.add(atual)

        # bateu em parede
        if 'blocked' in obs and self.tentativa is not None:
            self.bloqueados.add(self.tentativa)
        self.tentativa = None

        if 'breeze' in obs:
            self.brisas.add(atual)
        else:
            self.brisas.discard(atual)
            self.sem_poco.update(adj)
        if 'flash' not in obs:
            self.sem_flash.update(adj)

        # se so um vizinho tem possibilidade poco, entao ele tem poco
        self.pocos = set()
        for pos in self.brisas:
            candidatos = self.vizinhos(pos) - self.sem_poco - self.bloqueados
            if len(candidatos) == 1:
                self.pocos.update(candidatos)

    def acao_para(self, atual, destino, permitidos):
        origem = (*atual, self.dir)
        caminho = a_star(origem, destino, permitidos)
        if not caminho or len(caminho) < 2:
            return None
        prox = caminho[1]
        if prox[:2] != atual:
            return 'andar'
        if prox[2] == DIREITA[self.dir]:
            return 'virar_direita'
        return 'virar_esquerda'

    def escolher_acao(self, atual, obs):
        seguros = (self.sem_poco & self.sem_flash) | self.visitados
        seguros -= self.bloqueados | self.pocos
        adj = self.vizinhos(atual) - self.bloqueados
        dx, dy = DESLOCAMENTO[self.dir]
        frente = (atual[0] + dx, atual[1]+dy)
        atras = (atual[0] - dx, atual[1]-dy)
        inimigo = False
        for s in obs:
            if s == 'enemy' or s.startswith('enemy#'):
                inimigo = True
                break

        # coletar itens

        if 'redlight' in obs:
            return 'pegar_powerup', 'coleta'
        if 'bluelight' in obs or 'weaklight' in obs:
            return 'pegar_ouro', 'coleta'
        # fugir             
        if self.energy <= 20 and (self.dano_recente or inimigo or 'steps' in obs):
            # aceita risco de teletransporte
            # saidas = adj & self.sem_poco 
            # grupo = saidas & seguros
            # if len(grupo) == 0:
            #     grupo = saidas
            # if len(grupo) > 0:
            #     if atras in grupo:
            #         return 'andar_re', 'fuga'
            #     destino = None
            #     for p in grupo:
            #         if p == frente and inimigo:
            #             continue
            #         destino = p
            #         break
            #     if destino is None:
            #         destino = frente
            #     permitidos = seguros | {atual, destino}
            if atras in seguros:
                return 'andar_re', 'fuga'
            destino = max(seguros)
            return self.acao_para(atual, destino, seguros), 'fuga'
            # se nao houver saída, autodestruicao p outra pessoa nao ganhar pontos
            if self.energy < 10:
                pocos = self.pocos
                # if self.dano_recente and pocos:
                #     if atras in pocos:
                #         return 'andar_re', 'autodestruicao'
                destino = min(pocos)
                return self.acao_para(atual, destino, {atual, destino}), 'autodestruicao'
            
            # # combate
            # if inimigo:
            #     return 'atacar', 'defesa'

            # return 'virar_direita', 'defesa'

        #atacar
        if inimigo:
            return 'atacar', 'combate'

        #explorar
        fronteira = set()
        for pos in self.visitados:
            fronteira.update(self.vizinhos(pos))
        fronteira -= self.visitados | self.bloqueados | self.pocos
        for grupo in (fronteira & seguros, fronteira & self.sem_poco, fronteira):
            candidatos = list(grupo)
            while len(candidatos) >0:
                destino = candidatos[0]
                for p in candidatos:
                    if heuristica(atual, p) < heuristica(atual, destino):
                        destino=p
                permitidos = seguros | {atual, destino}
                acao = self.acao_para(atual,destino, permitidos)
                if acao:
                    return acao, 'exploracao'
                candidatos.remove(destino)
        return 'virar_direita', 'sem_caminho'

    
    # <summary>
    # Get Decision
    # </summary>
    # <returns>command string to new decision</returns>
    def GetDecision(self) -> str:
        if not self.status_novo or self.observacoes is None:
            return ''
        if self.energy <= 0 or self.state.lower() in ('ready', 'dead', 'gameover'):
            return ''
        
        obs = self.observacoes
        self.observacoes = None
        self.status_novo = False
        atual = (self.player.x, self.player.y)
        self.atualiza_memoria(atual, obs)
        acao, modo = self.escolher_acao(atual, obs)
        dx, dy = DESLOCAMENTO[self.dir]
        if acao == 'andar':
            self.tentativa = (atual[0] + dx, atual[1]+dy)
        elif acao == 'andar_re':
            self.tentativa = (atual[0] - dx, atual[1]-dy)
        self.dano_recente = max(0, self.dano_recente-1)

        if acao:
            print(f'{atual} {self.dir} | energia={self.energy} | '
                  f'{modo}: {acao} | obs={sorted(obs)}')
        return acao or ''
