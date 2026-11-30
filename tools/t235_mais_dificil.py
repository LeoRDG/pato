"""Tarefa 235: o jogo todo mais difícil (uma partida do zero ficou fácil demais).
- dificuldade_dano 0.7 -> 1.0: o pato leva o dano cheio dos inimigos (+43%).
- vida_inimigos_mult 2 -> 2.5: inimigos com +25% de vida (o chefe do Inferno fica de fora desse multiplicador).
- demonio_chefe vida/max_vida 2500 -> 3000 (+20%, acompanha).
Os multiplicadores por fase (t230) continuam por cima, então a diferença entre os mundos fica a mesma.
Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t235_mais_dificil.py
"""
from gd_mig import *

GLOBAIS = [('dificuldade_dano', 0.7, 1.0), ('vida_inimigos_mult', 2, 2.5)]
CHEFE = [('vida', 2500, 3000), ('max_vida', 2500, 3000)]


def migra(d):
    for nome, velho, novo in GLOBAIS:
        v = next(x for x in d['variables'] if x['name'] == nome)
        if v['value'] == velho:
            v['value'] = novo
    for nome, velho, novo in CHEFE:
        v = next(x for x in objeto(d, 'demonio_chefe')['variables'] if x['name'] == nome)
        if v['value'] == velho:
            v['value'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: next(x for x in d['variables'] if x['name'] == 'dificuldade_dano')['value'] != 0.7, 't235')
