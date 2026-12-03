"""Tarefa 275: projéteis dos inimigos com a máscara na parte sólida do desenho, sem o vazio nem o brilho em volta.
Oito animações do projetil_inimigo usavam a imagem inteira como máscara, contando a borda transparente e o brilho
como parte do tiro (a luz de Deus: miolo sólido de 17x17 numa imagem de 27x27). Cada uma passa a ter um retângulo
na caixa da parte sólida (alfa >= 200) de todos os quadros da animação, sem encolher além disso: a folga fica na
máscara do pato (t274). As que já são sólidas até a borda (olho, bomba, espinho) ficam como estão.
Pedido do usuário.
Rodar uma vez:  python3 tools/t275_mascaras_projeteis.py
"""
import os
from PIL import Image
from gd_mig import *

ALFA = 200


def animacoes(d):
    return [a for a in objeto(d, 'projetil_inimigo')['animations']
            if not (a['directions'][0]['sprites'][0].get('hasCustomCollisionMask')
                    and a['directions'][0]['sprites'][0].get('customCollisionMask'))]


def caixa_solida(d, a):
    res = {r['name']: r['file'] for r in d['resources']['resources']}
    u, tam = None, None
    for s in a['directions'][0]['sprites']:
        im = Image.open(os.path.join(RAIZ, res.get(s['image'], s['image']))).convert('RGBA')
        tam = im.size
        b = im.split()[3].point(lambda v: 255 if v >= ALFA else 0).getbbox()
        u = b if u is None else (min(u[0], b[0]), min(u[1], b[1]), max(u[2], b[2]), max(u[3], b[3]))
    return u, tam


def migra(d):
    for a in animacoes(d):
        (x0, y0, x1, y1), (w, h) = caixa_solida(d, a)
        if (x0, y0, x1, y1) == (0, 0, w, h):
            continue
        for s in a['directions'][0]['sprites']:
            s['hasCustomCollisionMask'] = True
            s['customCollisionMask'] = [[{'x': x0, 'y': y0}, {'x': x1, 'y': y0}, {'x': x1, 'y': y1}, {'x': x0, 'y': y1}]]
        print(f"  {a['name']}: {w}x{h} -> {x1 - x0}x{y1 - y0} em ({x0}, {y0}, {x1}, {y1})")


if __name__ == '__main__':
    roda(migra, lambda d: any(a['name'] == 'luz' for a in objeto(d, 'projetil_inimigo')['animations']
                              if a['directions'][0]['sprites'][0].get('customCollisionMask')), 't275')
