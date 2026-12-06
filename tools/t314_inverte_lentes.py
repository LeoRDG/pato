"""Tarefa 314: inverte o sentido das duas lentes, pelo que se vê: a lente "física" do negro afasta a imagem do centro (parece que
as coisas dão a volta) e a do branco a aproxima (parece que puxa). Agora o negro aproxima a imagem do centro (parece sugar) e o
branco a afasta (parece soprar). Só os sinais do shader mudam (s + d * ... - db * ...); intensidades e variáveis ficam.
Rodar uma vez:  python3 tools/t314_inverte_lentes.py
"""
import json
from gd_mig import *

VELHO = 'vec2 fonte = s - d * (re * re * negroK / r2) + db * (rb * rb * brancoK / rb2);'
NOVO = 'vec2 fonte = s + d * (re * re * negroK / r2) - db * (rb * rb * brancoK / rb2);'


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    assert c.count(VELHO) == 1
    c = c.replace(VELHO, NOVO)
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: NOVO in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't314')
