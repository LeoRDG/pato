"""Teste: velocidade dos inimigos (tools/t231_inimigos_mais_rapidos.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))


def test_multiplicador_global_aplicado_ao_nascer():
    assert next(v for v in D['variables'] if v['name'] == 'vel_inimigos_mult')['value'] > 1
    prep = m.folha(D, 'Inimigos')['events'][0]['events'][1]
    feitos = {a['parameters'][1] for e in prep['events'] for a in e.get('actions') or []
              if a['parameters'][2:] == ['*', 'GlobalVariable(vel_inimigos_mult)']}
    assert {'velocidade', 'segue', 'rolagem_vel', 'investida_vel'} <= feitos
