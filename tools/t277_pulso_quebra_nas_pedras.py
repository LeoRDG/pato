"""Tarefa 277: o pulso radial de luz do Deus final quebra onde toca as pedras (fragmento) que o bloqueiam.

Antes o anel era um círculo inteiro e atravessava as pedras (elas só estilhaçavam); só valia a sombra de quando o
pulso saiu. Agora o anel é desenhado em deus.pulso_segmentos pedaços (retas curtas); cada pedra que a frente do pulso
alcança marca como bloqueados os pedaços atrás dela (meia abertura = asin(pulso_sombra_escala * metade da largura da
pedra / distância)) e estilhaça, e esses pedaços não são mais desenhados naquele pulso: o anel fica cortado, com um
vão atrás de cada pedra. O pato só toma o dano se o pedaço do anel na direção dele não foi bloqueado.
Variáveis novas no deus (as que já existem ficam como estão): pulso_segmentos, pulso_sombra_escala, pulso_bloq
(lista criada na primeira escrita, 1 = bloqueado), e contadores pulso_i/_j/_ini/_n/_ang/_meia.
Só adiciona; rodar uma vez:  python3 tools/t277_pulso_quebra_nas_pedras.py
"""
from gd_mig import *

ids = Ids('t277')
d_ = 'deus'
PD = 'PrimitiveDrawing::'
N = 'deus.pulso_segmentos'
PASSO = f'(360 / {N})'
BLOQ_I = 'pulso_bloq[deus.pulso_i]'
DIST_PEDRA = 'sqrt(pow(fragmento.CenterX() - deus.pulso_x, 2) + pow(fragmento.CenterY() - deus.pulso_y, 2))'
SEG_PATO = (f'pulso_bloq[mod(floor(ToDeg(atan2(pato.CenterY() - deus.pulso_y, pato.CenterX() - deus.pulso_x)) / {PASSO})'
            f' + {N} * 2, {N})]')


def reta(r):
    def p(a):
        return (f'deus.pulso_x + cos(ToRad({a})) * ({r})', f'deus.pulso_y + sin(ToRad({a})) * ({r})')
    a0, a1 = f'deus.pulso_i * {PASSO}', f'(deus.pulso_i + 1) * {PASSO}'
    return p(a0) + p(a1)


def linha(r, esp):
    x0, y0, x1, y1 = reta(r)
    return X(PD + 'LineV2', 'pulso_anel', x0, y0, x1, y1, esp)


def migra(d):
    o = {x['name']: x for x in d['objects']}
    poe_vars(ids, o[d_]['variables'], d_, [
        ('pulso_segmentos', 180), ('pulso_sombra_escala', 0.9), ('pulso_i', 0), ('pulso_j', 0), ('pulso_ini', 0),
        ('pulso_n', 0), ('pulso_ang', 0), ('pulso_meia', 0)])
    # pulso_bloq (lista, 1 = bloqueado) não é declarada: nasce na primeira escrita; sem valor, não atrapalha quem lê as variáveis

    deus = acha(folha(d, 'InimigosParaiso')['events'], 'Deus')
    grupo_ = acha(deus['events'], 'Anel de ouro: o pulso')
    solta = next(e for e in grupo_['events'] if any(a['type']['value'] == 'Create' and a['parameters'][1] == 'pulso_anel'
                                                      for a in e['actions']))
    cresce = next(e for e in grupo_['events'] if any(a['type']['value'] == PD + 'Circle' for a in e['actions']))

    # ao soltar: nenhum pedaço bloqueado
    solta.setdefault('events', []).extend([
        ev([], [setn(d_, 'pulso_i', '=', '0')]),
        repete(N, [setn(d_, 'pulso_bloq[deus.pulso_i]', '=', '0'), setn(d_, 'pulso_i', '+', '1')])])

    # as pedras alcançadas bloqueiam os pedaços atrás delas
    pedras = next(e for e in cresce['events'] if e.get('type') == 'BuiltinCommonInstructions::ForEach'
                  and e['object'] == 'fragmento')
    pedras['actions'] = [
        setn(d_, 'pulso_ang', '=', 'ToDeg(atan2(fragmento.CenterY() - deus.pulso_y, fragmento.CenterX() - deus.pulso_x))'),
        setn(d_, 'pulso_meia', '=', f'ToDeg(asin(min(1, deus.pulso_sombra_escala * fragmento.Width() / 2 / max(1, {DIST_PEDRA}))))'),
        setn(d_, 'pulso_ini', '=', f'floor((deus.pulso_ang - deus.pulso_meia) / {PASSO})'),
        setn(d_, 'pulso_n', '=', f'ceil(2 * deus.pulso_meia / {PASSO}) + 1'),
        setn(d_, 'pulso_j', '=', '0')] + pedras['actions']
    pedras.setdefault('events', []).append(
        repete('deus.pulso_n', [
            setn(d_, f'pulso_bloq[mod(deus.pulso_ini + {N} * 2 + deus.pulso_j, {N})]', '=', '1'),
            setn(d_, 'pulso_j', '+', '1')]))

    # o anel deixa de ser círculo: pedaços não bloqueados
    cresce['actions'] = [a for a in cresce['actions'] if a['type']['value'] != PD + 'Circle']
    desenho = [
        ev([], [setn(d_, 'pulso_i', '=', '0')]),
        repete(N, [], [
            ev([num(d_, BLOQ_I, '=', '0')], [
                X(PD + 'OutlineColor', 'pulso_anel', 'deus.pulso_rastro_cor'),
                linha('max(1, deus.pulso_r - deus.pulso_rastro_passo * 2)', 'deus.pulso_rastro_espessura'),
                linha('max(1, deus.pulso_r - deus.pulso_rastro_passo)', 'deus.pulso_rastro_espessura'),
                X(PD + 'OutlineColor', 'pulso_anel', 'deus.pulso_cor'),
                linha('deus.pulso_r', 'deus.pulso_espessura')]),
            ev([], [setn(d_, 'pulso_i', '+', '1')])])]
    k = cresce['events'].index(pedras)
    cresce['events'][k + 1:k + 1] = desenho

    # dano: só se o pedaço do anel na direção do pato não foi bloqueado
    dano = next(e for e in cresce['events'] if any(c['parameters'][1:2] == ['pulso_acertou'] for c in e.get('conditions', [])))
    sub = dano['events'][0]
    sub['conditions'].append(num(d_, SEG_PATO, '=', '0'))


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'pulso_segmentos' for v in objeto(d, 'deus')['variables']), 't277')
