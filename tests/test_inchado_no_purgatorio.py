"""Teste: o condenado inchado fica no Purgatório (tools/t244_inchado_no_purgatorio.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
GRUPO = 'Condenado inchado (bolsa de bile)'


def n(cena):
    return sum(1 for i in m.cena(D, cena)['instances'] if i['name'] == 'condenado_inchado')


def test_inchado_saiu_do_inferno_e_entrou_no_purgatorio():
    assert n('Inferno') == 0
    assert n('Purgatorio') >= 1


def test_eventos_na_folha_do_purgatorio():
    assert any(e.get('name') == GRUPO for e in m.folha(D, 'InimigosPurgatorio')['events'])
    assert not any(e.get('name') == GRUPO for e in m.folha(D, 'InimigosInferno')['events'])
