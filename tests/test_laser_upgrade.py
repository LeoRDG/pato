"""Laser da mira sempre ligado (global mira_laser, t227; antes era o upgrade "laser"); o alvo fica escondido (mas continua sendo o ponto de mira do tiro)."""
import json, os, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
# a mira vive em Jogador > Controle das Armas > Mira e posicionamento (antes era o grupo Mira); procura no Jogador todo
MIRA = {'events': next(x for x in JOGO['externalEvents'] if x['name'] == 'Jogador')['events']}


def anda(evs):
    for e in evs:
        yield e
        yield from anda(e.get('events') or [])


def glob(nome):
    return next(x for x in JOGO['variables'] if x['name'] == nome)


def test_fora_do_catalogo():
    itens = [{c['name']: c['value'] for c in i['children']} for i in glob('loja_catalogo')['children']]
    assert not [i for i in itens if i['id'] == 'laser']
    assert any(c['name'] == 'laser' for c in glob('upgrades_removidos')['children'])
    assert glob('mira_laser')['value'] is True


def test_laser_com_mira_laser():
    desenha = [e for e in anda(MIRA['events']) if any(a['type']['value'] == 'PrimitiveDrawing::LineV2' for a in e.get('actions') or [])]
    assert len(desenha) == 1
    assert any(c['type']['value'] == 'BooleanVariable' and c['parameters'][:2] == ['mira_laser', 'True'] for c in desenha[0]['conditions'])


def test_alvo_escondido():
    assert any(a['type']['value'] == 'Hide' and a['parameters'][0] == 'alvo' and not e.get('conditions')
               for e in anda(MIRA['events']) for a in e.get('actions') or [])


def test_laser_e_o_mesmo_de_antes():
    """O desenho do laser é o mesmo que existia antes da limpeza dos eventos (commit 92014eb)."""
    sys.path.insert(0, os.path.join(RAIZ, 'tools'))
    import t64_laser_volta as t64
    novo = t64.evento()
    achados = [e for e in anda(MIRA['events']) if e.get('actions') == novo['actions']]
    # t220: o raio só é calculado com o laser ligado (antes rodava todo quadro sem desenhar nada); t227: mira_laser
    esperado = json.loads(json.dumps(novo['events']))
    esperado[0]['conditions'].insert(0, {'type': {'value': 'BooleanVariable'}, 'parameters': ['mira_laser', 'True', '']})
    for c in esperado[1]['conditions']:
        if c['parameters'][:3] == ['GlobalVariable(upgrades.laser)', '>', '0']:
            c.update({'type': {'value': 'BooleanVariable'}, 'parameters': ['mira_laser', 'True', '']})
    assert len(achados) == 1 and achados[0]['events'] == esperado
