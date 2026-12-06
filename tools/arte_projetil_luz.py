"""Arte do projétil do Deus (projetil_inimigo, animação "luz"): círculo branco brilhante, miolo cheio e brilho que some
suave até a borda. 324x324 (8x o tamanho na tela: o jogo reduz com suavização e deus.projetil_img_k = 0.125, ver t282).
Gerador de arte (roda uma vez; não mexe no jogo.json):  python3 tools/arte_projetil_luz.py
"""
import os
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = 324


def luz():
    yy, xx = np.mgrid[0:T, 0:T].astype(float)
    c = (T - 1) / 2
    d = np.hypot(xx - c, yy - c) / c  # 0 no centro, 1 na borda
    miolo = np.clip((0.34 - d) / 0.04, 0, 1)            # disco branco cheio, borda lisa
    brilho = np.clip(1 - d, 0, 1) ** 1.6 * 0.9          # halo largo que some até a borda
    a = np.clip(np.maximum(miolo, brilho), 0, 1)
    rgb = np.full((T, T, 3), 255)
    return Image.fromarray(np.dstack([rgb, a * 255]).astype(np.uint8), 'RGBA')


if __name__ == '__main__':
    luz().save(os.path.join(RAIZ, 'assets/inimigos/projeteis/luz.png'))
    print('ok')
