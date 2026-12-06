"""Tarefa 313: devolve a lente do buraco branco na camada base (t308 a tinha zerado porque o centro do branco ficava preto).
O filtro da camada base volta a ter brancoK, e agora desenha também o disco branco do shader (brancoDisco = 1) por cima da
deformação: o centro fica branco em vez de amostrar fora do buraco.
Rodar uma vez:  python3 tools/t313_branco_abaula_sem_ficar_preto.py
"""
import json
from gd_mig import *


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    a = 'base.uniforms.brancoK = 0;\n'
    assert c.count(a) == 1
    c = c.replace(a, 'base.uniforms.brancoDisco = 1; // t313: a lente do branco vale, com o disco branco por cima do centro\n')
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: 'base.uniforms.brancoDisco = 1' in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't313')
