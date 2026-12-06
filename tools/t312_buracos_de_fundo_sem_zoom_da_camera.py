"""Tarefa 312: os buracos de fundo apareciam mais para dentro da tela do que a posição configurada (e longe de onde a gravidade
das estrelas os coloca): o shader multiplicava a posição pelo zoom da camada base (z, ~0.71 na luta), mas as estrelas e a posição
buraco_*_x/y vivem na camada Estrelas, que não tem esse zoom. Fora do Juízo o shader passa a usar o zoom da camada Estrelas.
Rodar uma vez:  python3 tools/t312_buracos_de_fundo_sem_zoom_da_camera.py
"""
import json
from gd_mig import *


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    ini = c.index('  } else {\n    u.negro = [tela.width / 2 + n("buraco_negro_x")')
    fim = c.index('  }\n', ini + 10) + 4
    bloco = c[ini:fim]
    assert bloco.count('* z') == 6, bloco.count('* z')
    c = c[:ini] + bloco.replace('* z', '* zf') + c[fim:]
    a = 'const tempo = runtimeScene.getTimeManager().getTimeFromStart() / 1000;\n'
    assert c.count(a) == 1
    c = c.replace(a, a + '// t312: os buracos de fundo vivem na camada Estrelas (zoom próprio), não na base\nconst zf = runtimeScene.getLayer("Estrelas").getCameraZoom();\n')
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: 'const zf =' in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't312')
