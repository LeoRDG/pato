"""Tarefa 259: os dois buracos do Juízo são puxados para o lugar junto com as estrelas, e o branco perde o estouro.
- Os dois começam fora da tela, do lado deles (sign(dx) * (CameraWidth / 2 + juizo_buraco_entra_margem), 200 px além
  da borda, na altura final dy), e entram até juizo_*_dx/dy, suavizados (smoothstep).
- O progresso (juizo_negro_t / juizo_branco_t) só anda depois que a sucção começa (juizo_branco_ativo), em
  juizo_buraco_viagem; antes disso os dois ficam esperando fora da tela.
- O tamanho vai de juizo_buraco_tam_ini ao inteiro nos dois. No branco, juizo_branco_s passa a ser esse tamanho
  (o estouro da t257 sai: juizo_branco_u, surge_t e surge_k ficam sem uso), e o disco, o brilho e a luz seguem a
  posição puxada (juizo_branco_ox/oy).
- O branco só teleporta o pato depois de chegar (juizo_branco_t >= 1).
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t259_buracos_entram_com_as_estrelas.py
"""
from gd_mig import *

ids = Ids('t259')
VARS_DEUS = [('juizo_buraco_entra_margem', 200), ('juizo_branco_t', 0), ('juizo_branco_e', 0),
             ('juizo_branco_ox', 0), ('juizo_branco_oy', 0)]
CX, CY, CW = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)', 'CameraWidth("", 0)'


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def anda(q):
    return setn('deus', f'juizo_{q}_t', '=', f'min(1, deus.juizo_{q}_t + TimeDelta() / deus.juizo_buraco_viagem)')


def posicao(q):
    ini_x = f'sign(deus.juizo_{q}_dx) * ({CW} / 2 + deus.juizo_buraco_entra_margem)'
    return [
        setn('deus', f'juizo_{q}_e', '=', f'deus.juizo_{q}_t * deus.juizo_{q}_t * (3 - 2 * deus.juizo_{q}_t)'),
        setn('deus', f'juizo_{q}_ox', '=', f'{ini_x} + (deus.juizo_{q}_dx - {ini_x}) * deus.juizo_{q}_e'),
        setn('deus', f'juizo_{q}_oy', '=', f'deus.juizo_{q}_dy'),
    ]


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    j = grupo_juizo(d)

    # o evento que puxa (t256): agora anda só com a sucção, e vale para os dois buracos
    (puxa,) = [e for e in j['events'] if tem(e, 'SetNumberObjectVariable', 'deus', 'juizo_negro_ox')]
    puxa['actions'] = []
    puxa['events'] = [ev([bol('deus', 'juizo_branco_ativo', True)], [anda('negro'), anda('branco')]),
                      ev([], posicao('negro') + posicao('branco'))]

    evs = list(todos(j['events']))
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_negro')]
    comeco['actions'] += [setn('deus', 'juizo_branco_t', '=', '0'), setn('deus', 'juizo_branco_e', '=', '0')]

    # branco: sem estouro, tamanho e posição puxados
    (branco,) = [e for e in evs if tem(e, 'SetXY', 'juizo_branco_luz')]
    acts = branco['actions']
    (u,) = [a for a in acts if a['parameters'][:2] == ['deus', 'juizo_branco_u']]
    acts.remove(u)
    (s,) = [a for a in acts if a['parameters'][:2] == ['deus', 'juizo_branco_s']]
    s['parameters'][3] = 'deus.juizo_buraco_tam_ini + (1 - deus.juizo_buraco_tam_ini) * deus.juizo_branco_e'
    n = 0
    for a in acts:
        for i, p in enumerate(a['parameters']):
            if isinstance(p, str) and ('deus.juizo_branco_dx' in p or 'deus.juizo_branco_dy' in p):
                a['parameters'][i] = p.replace('deus.juizo_branco_dx', 'deus.juizo_branco_ox').replace('deus.juizo_branco_dy', 'deus.juizo_branco_oy')
                n += 1
    assert n == 6, n  # disco, brilho e luz, x e y

    (tele,) = [e for e in evs if tem(e, 'SetXY', 'pato') and 'juizo_branco_dx' in json.dumps(e['conditions'])]
    tele['conditions'].append(num('deus', 'juizo_branco_t', '>=', '1'))


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'juizo_buraco_entra_margem' for v in objeto(d, 'deus')['variables']), 't259')
