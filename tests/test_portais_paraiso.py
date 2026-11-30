"""Teste: portais normais no Paraíso (tools/t232_portais_paraiso.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
L = next(l for l in D['layouts'] if l['name'] == 'Paraiso')


def iv(i):
    return {v['name']: v['value'] for v in i['initialVariables']}


def test_portal_do_meio_e_portal_final():
    ps = [i for i in L['instances'] if i['name'] == 'portal']
    meio = [i for i in ps if not iv(i).get('final')]
    fim = [i for i in ps if iv(i).get('final')]
    assert len(meio) == 1 and len(fim) == 1
    assert iv(meio[0]).get('entrar_com_e') is True          # fica no caminho da luta: entra com E
    assert meio[0]['x'] < fim[0]['x']
    assert m.objeto(D, 'checkpoint_empireo') is None
    assert 'checkpoint_empireo' not in json.dumps(D)


def test_asas_ao_tocar_no_portal_do_meio():
    g = json.dumps(m.acha(L['events'], 'Checkpoint do Empíreo'))
    assert '"CollisionNP"}, "parameters": ["pato", "portal"' in g
    assert '["portal", "final", "False", ""]' in g
    assert 'asas_som_volume' in g and any(v['name'] == 'asas_som_volume' for v in L['variables'])


def test_sem_saida_automatica():
    assert m.acha(L['events'], 'Saída no Empíreo') is None
