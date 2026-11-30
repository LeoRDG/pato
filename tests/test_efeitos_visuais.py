"""Teste: efeitos visuais (tools/t243_efeitos_visuais.py)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m

D = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
EF = {v['name']: v['value'] for v in next(v for v in D['variables'] if v['name'] == 'efeitos')['children']}


def codigo(folha, grupo):
    g = m.acha(m.folha(D, folha)['events'], grupo)
    js = next(e for e in g['events'] if e['type'] == 'BuiltinCommonInstructions::JsCode')
    return js, '\n'.join(js['inlineCode'])


def test_numeros_em_variaveis():
    for k in ('flash_dano_dur', 'flash_dano_luz', 'hitstop_escala', 'hitstop_morte', 'hitstop_chefe', 'dash_eco_vida',
              'squash_pouso', 'transicao_saida', 'transicao_entrada', 'rastro_bala_tempo', 'morte_fade_dur',
              'moeda_brilho_mult_min'):
        assert k in EF
    _, js = codigo('Combate', 'Efeitos visuais')
    for k in EF:
        if k.startswith('transicao') or k == 'morte_fade_dur':
            continue
        assert f'"{k}"' in js, k


def test_clarao_em_todo_inimigo():
    for o in next(g for g in D['objectsGroups'] if g['name'] == 'Inimigo')['objects']:
        efs = {e['name']: e['effectType'] for e in m.objeto(D, o['name'])['effects']}
        assert efs.get('Clarao') == 'HslAdjustment', o['name']


def test_efeitos_inuteis_sairam():
    for nome in ('projetil', 'projetil_inimigo'):
        assert not any(e['effectType'] == 'MotionBlur' for e in m.objeto(D, nome)['effects'])


def test_sapo_tem_morte():
    a = next(a for a in m.objeto(D, 'sapo')['animations'] if a['name'] == 'morte')['directions'][0]
    assert not a['looping'] and len(a['sprites']) == 12
    for q in a['sprites']:
        r = next(r for r in D['resources']['resources'] if r['name'] == q['image'])
        assert os.path.exists(os.path.join(RAIZ, r['file']))


def test_clima_nas_fases():
    for c in ('Inferno', 'Purgatorio'):
        camadas = {la['name']: {e['name'] for e in la['effects']} for la in m.cena(D, c)['layers']}
        assert 'Clima' in camadas['Fundo'] and 'Brilho da cena' not in camadas['']


def test_eventos():
    js, _ = codigo('Combate', 'Efeitos visuais')
    assert js['parameterObjects'] == 'Inimigo'
    _, tr = codigo('Jogador', 'Transição de cena')
    assert 'requestChange' in tr and '_eventsFunction' in tr
    t = json.dumps(m.acha(m.folha(D, 'Combate')['events'], 'Morte do Inimigo'))
    assert t.count('efeitos.morte_fade_dur') == 2
