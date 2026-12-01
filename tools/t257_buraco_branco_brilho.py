"""Tarefa 257: o buraco branco do Juízo com cara de estrela branca (miolo branco liso e brilho largo e suave em volta,
como a referência do usuário) e surgindo do nada no lugar dele com um estouro.
- Objeto novo juizo_branco_luz (assets/paraiso/deus/buraco_branco.png, tools/arte_buraco_branco.py), atrás do disco
  (deus.feixe_z - juizo_branco_luz_dz), escalado para o miolo (juizo_branco_luz_miolo px na arte) bater com o raio.
  Opacidade juizo_branco_halo_op (235), tamanho extra do brilho juizo_branco_halo_escala (1).
- Estouro ao abrir: juizo_branco_u vai de 0 a 1 em juizo_branco_surge_t (0.35 s) e o tamanho é
  u + sin(u * 180°) * juizo_branco_surge_k (0.45): nasce do zero, passa do tamanho e assenta. Vale para o disco e o brilho.
- Some e é apagado junto com o juizo_buracos.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t257_buraco_branco_brilho.py
"""
from gd_mig import *

ids = Ids('t257')
ARTE = 'assets/paraiso/deus/buraco_branco.png'
VARS_DEUS = [('juizo_branco_surge_t', 0.35), ('juizo_branco_surge_k', 0.45), ('juizo_branco_u', 0), ('juizo_branco_s', 0),
             ('juizo_branco_halo_op', 235), ('juizo_branco_halo_escala', 1), ('juizo_branco_luz_miolo', 64),
             ('juizo_branco_luz_dz', 1)]
CX, CY = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)'
C = 'PrimitiveDrawing::Circle'


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def deus_evs(d):
    return acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events']


def migra(d):
    poe_recursos(d, [ARTE])
    poe_objeto(d, sprite(ids, 'juizo_branco_luz', [('luz', [ARTE], 1, 1, False)]), 'inimigos/chefe')
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)

    j = acha(deus_evs(d), 'Juízo: o feixe')
    evs = list(todos(j['events']))
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_negro')]
    comeco['actions'] += [
        X('Create', '', 'juizo_branco_luz', '0', '0', '""'),
        X('ChangePlan', 'juizo_branco_luz', '=', 'deus.feixe_z - deus.juizo_branco_luz_dz'),
        X('OpacityCapability::OpacityBehavior::SetValue', 'juizo_branco_luz', 'Opacity', '=', '0'),
        setn('deus', 'juizo_branco_u', '=', '0'),
        setn('deus', 'juizo_branco_s', '=', '0'),
    ]

    (branco,) = [e for e in evs if tem(e, C, 'juizo_buracos')]
    (circ,) = [a for a in branco['actions'] if a['type']['value'] == C]
    assert circ['parameters'][3] == 'deus.juizo_buraco_raio * (1 + deus.juizo_flare)', circ['parameters'][3]
    circ['parameters'][3] = 'deus.juizo_buraco_raio * (1 + deus.juizo_flare) * deus.juizo_branco_s'
    branco['actions'][:0] = [
        setn('deus', 'juizo_branco_u', '=', 'min(1, deus.juizo_branco_u + TimeDelta() / deus.juizo_branco_surge_t)'),
        setn('deus', 'juizo_branco_s', '=',
             'deus.juizo_branco_u + sin(ToRad(180 * deus.juizo_branco_u)) * deus.juizo_branco_surge_k'),
    ]
    branco['actions'] += [
        X('ScalableCapability::ScalableBehavior::SetValue', 'juizo_branco_luz', 'Scale', '=',
          'deus.juizo_buraco_raio * (1 + deus.juizo_flare) * deus.juizo_branco_s * deus.juizo_branco_halo_escala / deus.juizo_branco_luz_miolo'),
        X('SetXY', 'juizo_branco_luz', '=', f'{CX} + deus.juizo_branco_dx - juizo_branco_luz.Width() / 2',
          '=', f'{CY} + deus.juizo_branco_dy - juizo_branco_luz.Height() / 2'),
        X('OpacityCapability::OpacityBehavior::SetValue', 'juizo_branco_luz', 'Opacity', '=', 'deus.juizo_branco_halo_op'),
    ]
    # fechado: o brilho fica apagado
    pai = next(e for e in todos(j['events']) if branco in (e.get('events') or []))
    pai['events'].insert(pai['events'].index(branco) + 1, ev(
        [bol('deus', 'juizo_branco_ativo', False)],
        [X('OpacityCapability::OpacityBehavior::SetValue', 'juizo_branco_luz', 'Opacity', '=', '0')]))

    # apagado junto com o juizo_buracos (troca de fase, fim do golpe, morte)
    n = 0
    for e in todos(deus_evs(d)):
        acts = e.get('actions', [])
        for i, a in enumerate(list(acts)):
            if a['type']['value'] == 'Delete' and a['parameters'][0] == 'juizo_buracos':
                acts.insert(acts.index(a) + 1, X('Delete', 'juizo_branco_luz', ''))
                n += 1
    assert n >= 3, n


if __name__ == '__main__':
    roda(migra, lambda d: objeto(d, 'juizo_branco_luz') is not None, 't257')
