"""Tarefa 274: máscara do pato menor que o desenho, para os tiros de raspão não acertarem.
A máscara (x 6-30, y 11-31) contornava o pato desenhado quase exatamente. Passa a 20x17 (x 8-28, y 14-31): 2 px a menos
de cada lado e 3 px a menos no topo (a curva da cabeça), centrada como antes (o GDevelop espelha a máscara quando o
pato vira) e com a base no pé (não afunda nem flutua). Igual em todos os quadros, para o comportamento de plataforma
não mudar de tamanho entre animações. Pedido do usuário.
Rodar uma vez:  python3 tools/t274_mascara_pato.py
"""
from gd_mig import *

X0, Y0, X1, Y1 = 8, 14, 28, 31


def quadros(d):
    return [s for a in objeto(d, 'pato')['animations'] for di in a['directions'] for s in di['sprites']]


def migra(d):
    for s in quadros(d):
        assert s['hasCustomCollisionMask'], s['image']
        s['customCollisionMask'] = [[{'x': X0, 'y': Y0}, {'x': X1, 'y': Y0}, {'x': X1, 'y': Y1}, {'x': X0, 'y': Y1}]]


if __name__ == '__main__':
    roda(migra, lambda d: all(s['customCollisionMask'][0][0] == {'x': X0, 'y': Y0} for s in quadros(d)), 't274')
