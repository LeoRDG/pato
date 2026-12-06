"""Tarefa 283: o projétil branco do Deus (t282) sumia contra o céu claro. A imagem passa de 216 para 324 px: o disco branco
continua do mesmo tamanho na tela e o brilho em volta fica bem mais largo (tools/arte_projetil_luz.py). A máscara de colisão do
quadro "luz" é só deslocada 54 px (o centro da imagem maior), então a área que acerta o pato não muda.
Rodar uma vez:  python3 tools/t283_projetil_luz_mais_visivel.py
"""
from gd_mig import *


def migra(d):
    spr = [a for a in objeto(d, 'projetil_inimigo')['animations'] if a['name'] == 'luz'][0]['directions'][0]['sprites'][0]
    for poly in spr['customCollisionMask']:
        for p in poly:
            p['x'] += 54
            p['y'] += 54


def ja_aplicada(d):
    spr = [a for a in objeto(d, 'projetil_inimigo')['animations'] if a['name'] == 'luz'][0]['directions'][0]['sprites'][0]
    return min(p['x'] for p in spr['customCollisionMask'][0]) != 40


if __name__ == '__main__':
    roda(migra, ja_aplicada, 't283')
