"""Teste: placas de tutorial no Hub (tools/t246_tutorial_hub.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))


def test_variaveis_e_objetos():
    t = {v['name'] for v in next(v for v in D['variables'] if v['name'] == 'tutorial')['children']}
    assert {'cor_tecla', 'cor_texto', 'tam_tecla', 'tam_texto', 'opacidade'} <= t
    for nome in ('tutorial_tecla', 'tutorial_texto'):
        o = m.objeto(D, nome)
        assert o['type'] == 'TextObject::Text'
        assert {v['name'] for v in o['variables']} == {'pc', 'celular'}


def test_placas_no_hub_com_texto_de_pc_e_celular():
    placas = [i for i in m.cena(D, 'Hub')['instances'] if i['name'] in ('tutorial_tecla', 'tutorial_texto')]
    assert len(placas) >= 12
    teclas = set()
    for i in placas:
        v = {x['name']: x['value'] for x in i['initialVariables']}
        assert v['pc'] and v['celular']
        if i['name'] == 'tutorial_tecla':
            teclas.add(v['pc'])
    assert {'A   D', 'ESPACO', 'SHIFT', 'MOUSE', 'E'} <= teclas


def test_evento():
    g = m.acha(m.folha(D, 'Hubs')['events'], 'Tutorial do hub')
    js = '\n'.join(next(e for e in m.todos(g['events']) if e['type'] == 'BuiltinCommonInstructions::JsCode')['inlineCode'])
    assert 'toque' in js and '"celular"' in js and 'tutorial' in js
