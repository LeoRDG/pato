"""Tarefa 236: inimigos soltam menos moedas.
Cada moeda que um inimigo solta vale moeda.valor (10) e tem chance de x5 (chance_x5) ou x10 (chance_x10): com 0.25 e 0.08
a média era ~27 por moeda e uma partida soltava ~6200 só de inimigos (Inferno ~3700). Agora chance_x5 0.25 -> 0.12 e
chance_x10 0.08 -> 0.03: média ~17,5 por moeda (-36%), ~4000 por partida. As moedas colocadas nas fases não sorteiam
multiplicador, então não mudam. Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t236_menos_moedas.py
"""
from gd_mig import *

MUDA = [('chance_x5', 0.25, 0.12), ('chance_x10', 0.08, 0.03)]


def migra(d):
    for nome, velho, novo in MUDA:
        v = next(x for x in objeto(d, 'moeda')['variables'] if x['name'] == nome)
        if v['value'] == velho:
            v['value'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: next(x for x in objeto(d, 'moeda')['variables'] if x['name'] == 'chance_x10')['value'] != 0.08, 't236')
