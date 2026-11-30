"""Teste: armas parelhas e Eletricidade em toda arma (tools/t239_armas_e_eletricidade.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))


def arma(n):
    o = m.objeto(D, n)
    return {x['name']: x['value'] for x in o['variables']}, next(b for b in o['behaviors'] if b['type'].startswith('FireBullet'))


def test_dano_por_segundo_parelho():
    dps = {}
    for n in ('pistola', 'minigun', 'doze', 'lanca', 'm4', 'mp5', 'sniper'):
        v, b = arma(n)
        tiro = v['dano'] * b['BulletQuantity'] + v['dano_explosao']
        dps[n] = tiro * b['ShotsPerReload'] / (b['ShotsPerReload'] * v['cooldown_base'] + v['recarga_base'])
    assert all(80 <= x <= 115 for x in dps.values()), dps


def test_toda_arma_liga_as_balas():
    pato = {x['name']: x['value'] for x in m.objeto(D, 'pato')['variables']}
    for n in ('pistola', 'minigun', 'doze', 'lanca', 'm4', 'mp5', 'sniper'):
        v, _ = arma(n)
        vao = v['valocidade_bala'] * v['cooldown_base']
        assert max(pato['eletro_alcance'], vao * pato['eletro_folga']) > vao, n
    txt = json.dumps(m.folha(D, 'Combate'))
    assert 'Arma.valocidade_bala * Arma.cooldown_base * pato.eletro_folga' in txt
    assert '"eletro_len", "<=", "max(pato.eletro_alcance, eletro_alc)"' in txt
