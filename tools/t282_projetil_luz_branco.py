"""Tarefa 282: o projétil do Deus (projetil_inimigo, animação "luz") vira um círculo branco brilhante e suave.
A imagem passa de 27 para 216 px (tools/arte_projetil_luz.py); o tamanho na tela continua o mesmo porque a escala nos 6 eventos
que o criam é multiplicada por deus.projetil_img_k (0.125), a máscara de colisão do quadro é ampliada 8x (mesma área de antes) e o
evento JavaScript das estrelas (t281) liga a filtragem suave também nessa textura.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t282_projetil_luz_branco.py
"""
from gd_mig import *

ids = Ids('t282')


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', [('projetil_img_k', 0.125)])
    spr = [a for a in objeto(d, 'projetil_inimigo')['animations'] if a['name'] == 'luz'][0]['directions'][0]['sprites'][0]
    for poly in spr['customCollisionMask']:
        for p in poly:
            p['x'] *= 8
            p['y'] *= 8
    g = folha(d, 'InimigosParaiso')
    n = 0
    for e in todos(acha(g['events'], 'Deus')['events']):
        acts = e.get('actions', [])
        if any(a['type']['value'] == 'Create' and a['parameters'][1] == 'projetil_inimigo' for a in acts) and \
                any(a['parameters'][:2] == ['projetil_inimigo', 'Animation'] and a['parameters'][3] == '"luz"' for a in acts):
            (esc,) = [a for a in acts if a['type']['value'].endswith('SetValue') and a['parameters'][:2] == ['projetil_inimigo', 'Scale']]
            esc['parameters'][3] += ' * deus.projetil_img_k'
            n += 1
    assert n == 6, n
    est = acha(acha(g['events'], 'Deus')['events'], 'Estrelas')
    js = [e for e in est['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode'][0]
    js['inlineCode'] = js['inlineCode'].replace('const im = runtimeScene.getGame().getImageManager();\nfor (const n of ["estrela_p", "estrela_g"]) {\n  const t = im.getPIXITexture("assets/paraiso/deus/" + n + ".png");',
                                                'const im = runtimeScene.getGame().getImageManager();\nfor (const f of ["paraiso/deus/estrela_p", "paraiso/deus/estrela_g", "inimigos/projeteis/luz"]) {\n  const t = im.getPIXITexture("assets/" + f + ".png");')
    assert 'inimigos/projeteis/luz' in js['inlineCode']


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'projetil_img_k' for v in objeto(d, 'deus')['variables']), 't282')
