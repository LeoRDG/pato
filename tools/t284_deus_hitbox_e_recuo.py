"""Tarefa 284: o Deus ficava difícil de acertar.
- Área de acerto: o objeto deus (a pupila, 180 px) tinha uma máscara de 128 px de diâmetro, só a pupila. Agora é uma elipse de
  300 x 230 px (no mesmo tamanho de tela do olho, que tem uns 340 x 270 px na arte), centrada na pupila, nas 3 animações. A pupila
  anda até pupila_alcance dentro do olho e a área vai junto.
- Recuo da arma: a cada tiro a mira sobe `recuo` graus (soma até recuo_max, 35) e isso lançava a mira longe do olho, que fica
  embaixo. No voo (pato.voando) o recuo de cada tiro vale só pato.recuo_voo (0.3) do normal; no chão fica igual.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t284_deus_hitbox_e_recuo.py
"""
import math
from gd_mig import *

ids = Ids('t284')


def elipse(cx, cy, a, b, n=16):
    return [{'x': round(cx + a * math.cos(2 * math.pi * i / n), 1), 'y': round(cy + b * math.sin(2 * math.pi * i / n), 1)} for i in range(n)]


def pai_de(evs, alvo):
    for e in evs:
        if alvo in e.get('events', []):
            return e['events']
        r = pai_de(e.get('events', []), alvo)
        if r is not None:
            return r
    return None


def migra(d):
    poe_vars(ids, objeto(d, 'pato')['variables'], 'pato', [('recuo_voo', 0.3)])
    for a in objeto(d, 'deus')['animations']:
        for dr in a['directions']:
            for s in dr['sprites']:
                assert s['hasCustomCollisionMask']
                s['customCollisionMask'] = [elipse(90, 90, 150, 115)]

    sh = folha(d, 'Jogador')
    (tiro,) = [e for e in todos(sh['events']) if any(a['parameters'][:2] == ['recuo', '+'] for a in e.get('actions', []))]
    lista = pai_de(sh['events'], tiro)
    voo = bol('pato', 'voando', True)
    tiro['conditions'].append(bol('pato', 'voando', False))
    novo = ev(list(tiro['conditions'][:-1]) + [voo],
              [csetn('recuo', '+', 'Arma.recuo * pato.recuo_voo'), csetn('recuo', '=', 'min(recuo, pato.recuo_max)'), csetn('coice', '=', 'Arma.kick')])
    lista.insert(lista.index(tiro) + 1, novo)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'recuo_voo' for v in objeto(d, 'pato')['variables']), 't284')
