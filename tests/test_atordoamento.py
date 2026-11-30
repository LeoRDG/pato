"""Teste: espera entre atordoamentos (tools/t238_atordoamento_com_espera.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))


def test_atordoamento_respeita_a_espera():
    assert next(v for v in D['variables'] if v['name'] == 'atordoa_espera')['value'] > 0
    I = m.folha(D, 'Inimigos')['events']
    for idx, G in ((5, 'Terrestre'), (8, 'Voador')):
        acerto = I[idx]['events'][0]['events'][0]
        atord = json.dumps(acerto['events'][0])
        assert f'"TimeFromStart()", ">=", "{G}.atordoa_livre"' in atord
        assert 'GlobalVariable(atordoa_espera)' in atord
        if G == 'Voador':
            assert '"SetX"' in atord and '"SetX"' not in json.dumps(acerto['actions'])
