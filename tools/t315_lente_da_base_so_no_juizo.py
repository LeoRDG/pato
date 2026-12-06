"""Tarefa 315: a deformação da camada base (pato, chefe, inimigos, tiros) só vale no Juízo, quando os buracos são puxados para
dentro; com os buracos parados ao fundo só as camadas Fundo e Estrelas são deformadas.
Rodar uma vez:  python3 tools/t315_lente_da_base_so_no_juizo.py
"""
import json
from gd_mig import *

A = 'for (const f of cache.filtros) f.enabled = juizo || fundo;\n'


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    assert c.count(A) == 1
    c = c.replace(A, A + 'cache.filtros[2].enabled = juizo; // t315: a camada base só é deformada no Juízo\n')
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: 'cache.filtros[2].enabled = juizo' in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't315')
