"""Tarefa 276: o pigman atravessava o chão no salto quando estava perto de uma parede.
A máscara de todos os quadros do pigman tinha 6 pontos, 3 deles repetidos no mesmo canto (arestas de tamanho zero).
O teste de colisão do GDevelop com "ignorar bordas que só encostam", que o comportamento de plataforma usa para as
paredes, toma o eixo dessa aresta vazia como "só encostando" e responde que não há colisão com nada. No salto do ataque
o pigman anda devagar (salto_vx mínimo) em direção ao pato; encostado no pato perto da parede, ele entrava na parede
do tilemap e, já dentro dela, o chão (o mesmo tilemap) era ignorado e ele caía. Os pontos repetidos saem e fica o mesmo
retângulo de 4 pontos em cada quadro: tamanho e posição da máscara não mudam.
Rodar uma vez:  python3 tools/t276_mascara_pigman_sem_pontos_repetidos.py
"""
from gd_mig import *


def quadros(d):
    return [s for a in objeto(d, 'pigman')['animations'] for di in a['directions'] for s in di['sprites']]


def repetido(poly):
    return any(poly[k] == poly[(k + 1) % len(poly)] for k in range(len(poly)))


def migra(d):
    for s in quadros(d):
        if not s.get('hasCustomCollisionMask'):
            continue
        novo = []
        for poly in s['customCollisionMask']:
            pts = [p for k, p in enumerate(poly) if p != poly[k - 1]]
            assert len(pts) >= 3, s['image']
            novo.append(pts)
        s['customCollisionMask'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: not any(repetido(p) for s in quadros(d) if s.get('hasCustomCollisionMask')
                                  for p in s['customCollisionMask']), 't276')
