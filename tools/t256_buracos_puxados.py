"""Tarefa 256: no Juízo, o buraco negro sai de Deus e é puxado até o lugar dele, crescendo no caminho, em vez de
aparecer do nada (o branco continua surgindo no lugar; ver t257).
- Progresso deus.juizo_negro_t (0 a 1) anda em juizo_buraco_viagem (1 s) desde o começo do golpe; suavizado
  (smoothstep) em juizo_negro_e.
- A posição (juizo_negro_ox/oy, relativa ao centro da câmera) vai de Deus até juizo_negro_dx/dy.
- O raio vai de juizo_buraco_tam_ini (0.15) do tamanho até o tamanho inteiro; a lente negra (raio e força) cresce junto.
- O negro fica visível na viagem (juizo_buraco_viagem_vis, 1) e some para juizo_negro_vis quando chega.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t256_buracos_puxados.py
"""
from gd_mig import *

ids = Ids('t256')
VARS_DEUS = [('juizo_buraco_viagem', 1), ('juizo_buraco_tam_ini', 0.15), ('juizo_buraco_viagem_vis', 1),
             ('juizo_negro_t', 0), ('juizo_negro_e', 0), ('juizo_negro_ox', 0), ('juizo_negro_oy', 0)]
CX, CY = 'CameraCenterX("", 0)', 'CameraCenterY("", 0)'


def tam(qual):
    return f'(deus.juizo_buraco_tam_ini + (1 - deus.juizo_buraco_tam_ini) * deus.juizo_{qual}_e)'


def puxa(qual):
    return [
        setn('deus', f'juizo_{qual}_t', '=', f'min(1, deus.juizo_{qual}_t + TimeDelta() / deus.juizo_buraco_viagem)'),
        setn('deus', f'juizo_{qual}_e', '=', f'deus.juizo_{qual}_t * deus.juizo_{qual}_t * (3 - 2 * deus.juizo_{qual}_t)'),
        setn('deus', f'juizo_{qual}_ox', '=',
             f'(deus.cx - {CX}) + (deus.juizo_{qual}_dx - (deus.cx - {CX})) * deus.juizo_{qual}_e'),
        setn('deus', f'juizo_{qual}_oy', '=',
             f'(deus.cy - {CY}) + (deus.juizo_{qual}_dy - (deus.cy - {CY})) * deus.juizo_{qual}_e'),
    ]


def evento_puxa():
    return ev([bol('deus', 'juizo_ativo', True), bol('deus', 'morto', False)], puxa('negro'))


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def tem(e, tipo, *inicio):
    return any(a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio) for a in e.get('actions', []))


def param(e, tipo, inicio, i, velho, novo):
    (a,) = [a for a in e['actions'] if a['type']['value'] == tipo and a['parameters'][:len(inicio)] == list(inicio)]
    assert a['parameters'][i] == velho, (tipo, inicio, a['parameters'][i])
    a['parameters'][i] = novo


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    j = grupo_juizo(d)
    evs = list(todos(j['events']))

    # começo do golpe: progresso zerado
    (comeco,) = [e for e in evs if tem(e, 'Create', '', 'juizo_negro')]
    comeco['actions'] += [setn('deus', 'juizo_negro_t', '=', '0'), setn('deus', 'juizo_negro_e', '=', '0')]

    # desenho: sobe o evento que puxa para antes do desenho
    (desenho,) = [e for e in j['events'] if any(tem(f, 'PrimitiveDrawing::Circle', 'juizo_negro') for f in todos(e.get('events', [])))]
    j['events'].insert(j['events'].index(desenho), evento_puxa())
    filhos = desenho['events']
    # o negro aparece na viagem e some ao chegar (depois do cálculo de juizo_negro_k)
    (negro,) = [f for f in filhos if tem(f, 'PrimitiveDrawing::Circle', 'juizo_negro')]
    filhos.insert(filhos.index(negro), ev([], [setn('deus', 'juizo_negro_k', '=',
        'max(deus.juizo_negro_k, (1 - deus.juizo_negro_e) * deus.juizo_buraco_viagem_vis)')]))

    C = 'PrimitiveDrawing::Circle'
    param(negro, C, ['juizo_negro'], 1, f'{CX} + deus.juizo_negro_dx', f'{CX} + deus.juizo_negro_ox')
    param(negro, C, ['juizo_negro'], 2, f'{CY} + deus.juizo_negro_dy', f'{CY} + deus.juizo_negro_oy')
    param(negro, C, ['juizo_negro'], 3, 'deus.juizo_buraco_raio', f'deus.juizo_buraco_raio * {tam("negro")}')
    L = 'SetLayerEffectParameter'
    for camada in ('"Fundo"', '"Estrelas"'):
        param(negro, L, ['', camada, '"Lente negra"', '"centerX"'], 4,
              '(CameraWidth("", 0) / 2 + deus.juizo_negro_dx) / CameraWidth("", 0)',
              '(CameraWidth("", 0) / 2 + deus.juizo_negro_ox) / CameraWidth("", 0)')
        param(negro, L, ['', camada, '"Lente negra"', '"centerY"'], 4,
              '(CameraHeight("", 0) / 2 + deus.juizo_negro_dy) / CameraHeight("", 0)',
              '(CameraHeight("", 0) / 2 + deus.juizo_negro_oy) / CameraHeight("", 0)')
        param(negro, L, ['', camada, '"Lente negra"', '"radius"'], 4,
              'deus.juizo_lente_raio', f'deus.juizo_lente_raio * {tam("negro")}')
        param(negro, L, ['', camada, '"Lente negra"', '"strength"'], 4,
              'deus.juizo_lente_negra', 'deus.juizo_lente_negra * deus.juizo_negro_e')


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'juizo_buraco_viagem' for v in objeto(d, 'deus')['variables']), 't256')
