"""Arte das estrelas do céu (objeto estrela): pontos redondos e brancos com um brilho curto em volta, em vez dos quadrados
da apresentação (a cor vem do ChangeColor e o tamanho de estrela.tam e da profundidade). estrela_p 72x72, estrela_g 120x120 (8x o tamanho na tela: o jogo as reduz com suavização, ver t281; deus.estrela_img_k = 0.125).
Gerador de arte (roda uma vez; não mexe no jogo.json):  python3 tools/arte_estrelas_redondas.py
"""
import os
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(RAIZ, 'assets/paraiso/deus')


def estrela(tam, nucleo, halo):
    yy, xx = np.mgrid[0:tam, 0:tam].astype(float)
    c = (tam - 1) / 2
    d = np.hypot(xx - c, yy - c)
    miolo = np.clip((nucleo - d) / 2 + 0.5, 0, 1)
    brilho = np.exp(-(d / halo) ** 2 / 2) * 0.5
    a = np.clip(np.maximum(miolo, brilho), 0, 1)
    a *= np.clip((c - d), 0, 1)
    rgb = np.full((tam, tam, 3), 255)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    estrela(72, 12, 16).save(os.path.join(P, 'estrela_p.png'))
    estrela(120, 20, 27).save(os.path.join(P, 'estrela_g.png'))
    print('ok')
