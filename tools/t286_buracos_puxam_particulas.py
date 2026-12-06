"""Tarefa 286: os buracos do Juízo avisam o que são antes do feixe, agindo sobre partículas ao fundo.
Um desenho novo (juizo_particulas, atrás dos buracos) mostra, enquanto o Juízo está ativo:
- no buraco NEGRO: partículas quentes que entram em espiral de longe e somem ao chegar na borda (a sucção que o denuncia, já que
  o negro quase não aparece);
- no buraco BRANCO: partículas frias que jorram do centro para fora e somem.
As duas andam e crescem com os buracos (mesmo tamanho e posição puxados da t285). Cada partícula tem uma fase fixa (i / qtd) e
um ângulo próprio (ângulo áureo), então o fluxo é contínuo e sem sorteio por quadro.
Variáveis (no deus): juizo_part_qtd 60 por buraco, juizo_part_vel 0.7 (voltas por segundo), juizo_part_raio_k 3.2 (onde a partícula
nasce/some, em raios do buraco), juizo_part_tam 5 (px), juizo_part_giro 140 (graus de espiral do negro), juizo_part_giro_branco 28, juizo_part_angulo 137.5 (ângulo áureo entre partículas),
juizo_part_curva_negro/branco, juizo_part_encolhe_negro/branco (quanto cada partícula encolhe), juizo_part_op 230,
juizo_part_cor_negro, juizo_part_cor_branco. Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t286_buracos_puxam_particulas.py
"""
import copy
from gd_mig import *

ids = Ids('t286')
VARS_DEUS = [('juizo_part_qtd', 60), ('juizo_part_vel', 0.7), ('juizo_part_raio_k', 3.2), ('juizo_part_tam', 5),
             ('juizo_part_giro', 140), ('juizo_part_giro_branco', 28), ('juizo_part_angulo', 137.5),
             ('juizo_part_curva_negro', 1.6), ('juizo_part_curva_branco', 1.8), ('juizo_part_encolhe_negro', 0.6), ('juizo_part_encolhe_branco', 0.7), ('juizo_part_op', 230), ('juizo_part_cor_negro', '255;205;140'),
             ('juizo_part_cor_branco', '205;230;255'), ('juizo_pi', 0), ('juizo_pu', 0)]
CX, CY = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)'
PD = 'PrimitiveDrawing::'
P = 'juizo_particulas'
N = 'deus.juizo_part_qtd'


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def tam(q):
    return f'(deus.juizo_buraco_tam_ini + (1 - deus.juizo_buraco_tam_ini) * deus.juizo_{q}_e)'


def particula(q):
    R = f'(deus.juizo_buraco_raio * {tam(q)})'
    ang = 'deus.juizo_pi * deus.juizo_part_angulo'
    u = 'deus.juizo_pu'
    borda = f'min(1, {u} * 6) * min(1, (1 - {u}) * 6)'
    if q == 'negro':
        a = f'ToRad({ang} + deus.juizo_part_giro * {u})'
        r = f'{R} * (1 + (deus.juizo_part_raio_k - 1) * pow(1 - {u}, deus.juizo_part_curva_negro))'
        cor, raio = 'deus.juizo_part_cor_negro', f'deus.juizo_part_tam * (1 - deus.juizo_part_encolhe_negro * {u})'
    else:
        a = f'ToRad({ang} + deus.juizo_part_giro_branco * {u})'
        r = f'{R} * (1 + (deus.juizo_part_raio_k - 1) * (1 - pow(1 - {u}, deus.juizo_part_curva_branco)))'
        cor, raio = 'deus.juizo_part_cor_branco', f'deus.juizo_part_tam * (1 - deus.juizo_part_encolhe_branco * {u})'
    return [
        setn('deus', 'juizo_pu', '=', f'mod(TimeFromStart() * deus.juizo_part_vel + deus.juizo_pi / {N}, 1)'),
        X(PD + 'FillColor', P, cor),
        X(PD + 'FillOpacity', P, '=', f'deus.juizo_part_op * {borda}'),
        X(PD + 'Circle', P, f'{CX} + deus.juizo_{q}_ox + cos({a}) * ({r})', f'{CY} + deus.juizo_{q}_oy + sin({a}) * ({r})', raio),
        setn('deus', 'juizo_pi', '+', '1'),
    ]


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    base = objeto(d, 'juizo_buracos')
    if not any(o['name'] == P for o in d['objects']):
        o = copy.deepcopy(base)
        o['name'] = P
        o['persistentUuid'] = ids('obj')
        o['outlineOpacity'] = 0
        o['outlineSize'] = 0
        o['effects'] = [e for e in o['effects'] if e['effectType'] == 'AdvancedBloom']
        d['objects'].append(o)

    j = grupo_juizo(d)
    evs = list(todos(j['events']))
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_negro')]
    comeco['actions'] += [X('Create', '', P, '0', '0', '""'), X('ChangePlan', P, '=', 'deus.feixe_z - 2')]

    # apagar junto com os buracos
    n = 0
    for e in todos(folha(d, 'InimigosParaiso')['events']):
        for k, a in enumerate(list(e.get('actions', []))):
            if a['type']['value'] == 'Delete' and a['parameters'] == ['juizo_buracos', '']:
                e['actions'].insert(k + 1, X('Delete', P, ''))
                n += 1
    assert n == 3, n

    # desenho: logo depois do evento que desenha o negro e o branco
    (desenha,) = [e for e in j['events'] if tem(e, 'SetNumberObjectVariable', 'deus', 'juizo_flare')]
    novo = ev([bol('deus', 'juizo_ativo', True), bol('deus', 'morto', False)],
              [setn('deus', 'juizo_pi', '=', '0'), X(PD + 'OutlineOpacity', P, '=', '0'), X(PD + 'OutlineSize', P, '=', '0')],
              [repete(N, particula('negro')),
               ev([bol('deus', 'juizo_branco_ativo', True)], [setn('deus', 'juizo_pi', '=', '0')],
                  [repete(N, particula('branco'))])])
    j['events'].insert(j['events'].index(desenha) + 1, novo)


if __name__ == '__main__':
    roda(migra, lambda d: any(o['name'] == P for o in d['objects']), 't286')
