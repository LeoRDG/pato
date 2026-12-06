"""Tarefa 308:
- O buraco branco ficava preto: o desenho dele (juizo_buracos) está na camada base e o filtro de lente da t305 nessa camada
  deformava o centro do branco. O filtro da camada base passa a não ter a lente do branco (brancoK = 0), só a do negro.
- Sucção e viagem dos buracos mais lentas (juizo_sugar e juizo_buraco_viagem 1.7 -> 2.8, juizo_sugar_acel 3400 -> 2000 para as
  estrelas ainda chegarem juntas; só se ainda forem os valores anteriores).
- A gravidade do negro no pato só vale com o buraco assentado (juizo_negro_t >= 1), não enquanto ele está chegando.
Rodar uma vez:  python3 tools/t308_juizo_mais_lento_e_branco.py
"""
import json
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        for n, a, b in (('juizo_sugar', 1.7, 2.8), ('juizo_buraco_viagem', 1.7, 2.8), ('juizo_sugar_acel', 3400, 2000)):
            if v['name'] == n and v['value'] == a:
                v['value'] = b
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (puxa,) = [e for e in j['events'] if any(a['parameters'][:3] == ['pato', 'voo_vx', '+'] and 'juizo_pato_g' in a['parameters'][3] for a in e.get('actions', []))]
    puxa['conditions'].append(num('deus', 'juizo_negro_t', '>=', '1'))
    (js,) = [e for e in j['events'] if e.get('type') == 'BuiltinCommonInstructions::JsCode']
    lista = isinstance(js['inlineCode'], list)
    c = '\n'.join(js['inlineCode']) if lista else js['inlineCode']
    a = 'base.uniforms.jatoForca = 0;\n'
    assert c.count(a) == 1
    c = c.replace(a, a + 'base.uniforms.brancoK = 0;\n')
    js['inlineCode'] = c.split('\n') if lista else c


if __name__ == '__main__':
    roda(migra, lambda d: 'base.uniforms.brancoK = 0' in json.dumps(acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')['events']), 't308')
