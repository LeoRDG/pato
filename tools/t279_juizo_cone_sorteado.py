"""Tarefa 279: o feixe do Juízo vira um cone e o sentido da varrida é sorteado a cada golpe.
- Cone: sai fino do olho (juizo_cone_base, 30 px) e abre juizo_cone_graus (6°) para cada lado; desenhado como um
  polígono (externo e miolo) em vez de uma linha; o dano e a folga do buraco negro seguem a largura do cone na distância.
- Sentido: no começo do golpe deus.juizo_sentido vira 1 (esquerda para a direita) ou -1 (direita para a esquerda).
  O buraco NEGRO (a entrada) fica no lado onde a varrida termina e o BRANCO (a saída) no lado onde ela começa:
  esquerda->direita: negro à direita, branco à esquerda; direita->esquerda: o contrário. juizo_negro_dx e
  juizo_branco_dx passam a valer só pelo módulo (o sinal vem do sentido).
- A varrida passa juizo_arco_extra (30°) da horizontal nas duas pontas, para o feixe sair de cima do negro antes de acabar.
- O branco só some no fim da varrida (antes sumia quando o feixe passava, mas agora é a saída e fica no começo).
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t279_juizo_cone_sorteado.py
"""
from gd_mig import *

ids = Ids('t279')
VARS_DEUS = [('juizo_sentido', 1), ('juizo_arco_extra', 30), ('juizo_cone_base', 30), ('juizo_cone_graus', 6)]
CX, CY = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)'
S = 'deus.juizo_sentido'
ANG = 'ToRad(deus.juizo_ang)'


def hw(d):
    """meia largura do cone a d px do olho"""
    return f'(deus.juizo_cone_base / 2 + ({d}) * tan(ToRad(deus.juizo_cone_graus)))'


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def cone(fator, cor, op):
    ex, ey = 'deus.cx', 'deus.cy'
    h0, h1 = f'{hw("0")} * {fator}', f'{hw("deus.juizo_alcance")} * {fator}'
    px, py = f'(-sin({ANG}))', f'cos({ANG})'
    fx, fy = f'cos({ANG}) * deus.juizo_alcance', f'sin({ANG}) * deus.juizo_alcance'
    P = 'PrimitiveDrawing::'
    return [X(P + 'FillColor', 'juizo_feixe', cor), X(P + 'FillOpacity', 'juizo_feixe', '=', op),
            X(P + 'BeginFillPath', 'juizo_feixe', f'{ex} + {px} * {h0}', f'{ey} + {py} * {h0}'),
            X(P + 'PathLineTo', 'juizo_feixe', f'{ex} + {fx} + {px} * {h1}', f'{ey} + {fy} + {py} * {h1}'),
            X(P + 'PathLineTo', 'juizo_feixe', f'{ex} + {fx} - {px} * {h1}', f'{ey} + {fy} - {py} * {h1}'),
            X(P + 'PathLineTo', 'juizo_feixe', f'{ex} - {px} * {h0}', f'{ey} - {py} * {h0}'),
            X(P + 'closePath', 'juizo_feixe'), X(P + 'EndFillPath', 'juizo_feixe')]


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    j = grupo_juizo(d)
    evs = list(todos(j['events']))

    # começo do golpe: sorteia o sentido e espelha os buracos
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_negro')]
    acts = comeco['actions']
    (i,) = [k for k, a in enumerate(acts) if a['parameters'][:2] == ['deus', 'juizo_ang']]
    acts[i:i + 1] = [
        setn('deus', 'juizo_sentido', '=', '1 - 2 * RandomInRange(0, 1)'),
        setn('deus', 'juizo_negro_dx', '=', f'abs(deus.juizo_negro_dx) * {S}'),
        setn('deus', 'juizo_branco_dx', '=', f'-abs(deus.juizo_branco_dx) * {S}'),
        setn('deus', 'juizo_ang', '=', f'-90 - (90 + deus.juizo_arco_extra) * {S}'),
    ]

    # a varrida
    (feixe,) = [e for e in evs if tem(e, 'SetNumberObjectVariable', 'deus', 'juizo_negro_livre')]
    a = feixe['actions']
    for k, x in enumerate(a):
        p = x['parameters']
        if p[:2] == ['deus', 'juizo_ang']:
            p[3] = (f'-90 - (90 + deus.juizo_arco_extra) * {S} + (180 + 2 * deus.juizo_arco_extra) * {S} * '
                    'min(1, deus.ObjectTimerElapsedTime("golpe") / deus.juizo_varrer)')
        elif p[:2] == ['deus', 'juizo_negro_livre']:
            dist = ('max(1, sqrt(pow(CameraCenterX("", 0) + deus.juizo_negro_dx - deus.cx, 2) + '
                    'pow(CameraCenterY("", 0) + deus.juizo_negro_dy - deus.cy, 2)))')
            p[3] = f'ToDeg(atan2({hw(dist)} + deus.juizo_folga + deus.juizo_buraco_raio, {dist}))'
    linhas = [k for k, x in enumerate(a) if x['type']['value'].endswith('LineV2')]
    assert len(linhas) == 2, linhas
    i0 = [k for k, x in enumerate(a) if x['type']['value'].endswith('OutlineColor') and x['parameters'][0] == 'juizo_feixe'][0]
    a[i0:linhas[-1] + 1] = ([X('PrimitiveDrawing::OutlineSize', 'juizo_feixe', '=', '0')] +
                            cone('1', 'deus.juizo_cor', 'deus.juizo_feixe_op') +
                            cone('deus.juizo_miolo', 'deus.juizo_miolo_cor', 'deus.juizo_feixe_op'))

    # dano: dentro do cone
    (dano,) = [e for e in feixe['events'] if tem(e, 'SetNumberObjectVariable', 'pato', 'vida')]
    along = f'((pato.CenterX() - deus.cx) * cos({ANG}) + (pato.CenterY() - deus.cy) * sin({ANG}))'
    for c in dano['conditions']:
        if c['type']['value'].endswith('CompareNumbers') and c['parameters'][2] == 'deus.juizo_largura / 2 + deus.juizo_folga':
            c['parameters'][2] = f'{hw(along)} + deus.juizo_folga'
    assert 'juizo_largura' not in json.dumps(feixe)

    # revelar o negro quando o feixe saiu inteiro de cima dele (nos dois sentidos)
    (rev,) = [e for e in feixe['events'] if tem(e, 'SetBooleanObjectVariable', 'deus', 'juizo_revelado', 'True')]
    (c,) = [c for c in rev['conditions'] if c['type']['value'].endswith('CompareNumbers')]
    c['parameters'] = [f'{S} * (deus.juizo_ang - deus.juizo_negro_ang)', '>', 'deus.juizo_negro_livre']

    # o branco (saída) fica até o fim da varrida
    (fb,) = [e for e in feixe['events'] if tem(e, 'SetBooleanObjectVariable', 'deus', 'juizo_branco_ativo', 'False')]
    for c in fb['conditions']:
        if c['type']['value'].endswith('CompareNumbers'):
            fb['conditions'][fb['conditions'].index(c)] = timer('deus', 'golpe', '>', 'deus.juizo_varrer')


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'juizo_sentido' for v in objeto(d, 'deus')['variables']), 't279')
