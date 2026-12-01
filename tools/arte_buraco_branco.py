"""Arte do buraco branco do Juízo (objeto juizo_branco_luz): miolo branco liso e um brilho largo e suave em volta,
caindo devagar até sumir na borda. O miolo tem raio MIOLO pixels (um quarto do lado); o jogo escala o sprite para o
miolo bater com juizo_buraco_raio.
Gerador de arte (roda uma vez; não mexe no jogo.json):  python3 tools/arte_buraco_branco.py
"""
import os
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAM, MIOLO = 256, 64


def buraco_branco():
    yy, xx = np.mgrid[0:TAM, 0:TAM].astype(float)
    c = (TAM - 1) / 2
    d = np.hypot(xx - c, yy - c)
    miolo = np.clip(MIOLO + 0.5 - d, 0, 1)                  # disco liso com borda antisserrilhada
    fora = np.clip((d - MIOLO) / (c - MIOLO), 0, 1)          # 0 na borda do miolo, 1 na borda da imagem
    brilho = 0.75 * np.exp(-2.4 * fora) * (1 - fora) ** 1.5  # cai rápido perto do miolo e some liso na borda
    a = np.clip(np.maximum(miolo, brilho), 0, 1)
    rgb = np.ones((TAM, TAM, 3)) * 255
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    buraco_branco().save(os.path.join(RAIZ, 'assets/paraiso/deus/buraco_branco.png'))
    print('ok')
