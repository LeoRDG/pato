"""Teste: ajustes na luta com Deus (tools/t242_deus_ajustes.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
DEUS = next(e for e in m.folha(D, 'InimigosParaiso')['events'] if e.get('name') == 'Deus')['events']
V = {x['name']: x['value'] for x in m.objeto(D, 'deus')['variables']}


def test_luzes_perpendiculares_na_investida():
    inv = next(e for e in DEUS if e.get('name') == 'Anel azul: investida')
    t = json.dumps(inv)
    assert 'ToDeg(deus.investida_a) + 90' in t and 'ToDeg(deus.investida_a) - 90' in t
    tiro = next(e for e in m.todos(inv['events']) if '"investida_tiro_intervalo"' in json.dumps(e.get('conditions', [])) or
                'deus.investida_tiro_intervalo' in json.dumps(e.get('conditions', [])))
    assert len(tiro['events']) == 2      # um lado por sub-evento
    for k in ('investida_tiro_intervalo', 'investida_tiro_vel', 'investida_tiro_dano', 'investida_tiro_ttl'):
        assert V[k] > 0


def test_juizo_nao_mata_protetores():
    juizo = next(e for e in DEUS if e.get('name') == 'Juízo: o feixe')
    assert '"canalizador", "vida", "=", "0"' not in json.dumps(juizo)
