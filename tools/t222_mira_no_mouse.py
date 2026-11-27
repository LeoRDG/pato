"""Tarefa 222: a mira segue o mouse, com o recuo.

O alvo (a cruz da mira, onde o anel de recarga e o tiro vão) estava na projeção do mouse na linha do cano, nunca mais
perto do bocal que alvo.dist_min (t85): perto do pato ele ficava num círculo em volta da arma e girava com ela, longe
do mouse, e dava a sensação de mira imprevisível. (A t87/t88 já tinha posto a mira no mouse, mas o jogo.json voltou
para a t85 no commit 01a5914.)
Agora o alvo é o ponto de mira (mira_x, mira_y: o mouse no computador, o analógico no celular) girado em volta da mão
do pato pelo mesmo ângulo que o recuo gira a arma: sem recuo fica exatamente no mouse; atirando, sobe junto com a arma
e volta conforme o recuo decai, e o tiro (FireTowardObject alvo) vai para ele, então o recuo continua desviando o tiro.
- Variável nova do alvo (só se faltar): giro (radianos; quanto o recuo gira a mira neste quadro).
- Evento Cano e alvo: o alvo.d = max(alvo.dist_min, ...) vira alvo.giro = -mira_lado * ToRad(recuo), e o SetXY gira
  (mira_x, mira_y) por alvo.giro em volta de (pato.CenterX(), pato.Y() + pato.Height() * 0.68), o ponto em que a arma
  gira. As variáveis dist_min e d do alvo saem (não são mais usadas por nada).
Rodar uma vez:  python3 tools/t222_mira_no_mouse.py
"""
from gd_mig import *

PX, PY = 'pato.CenterX()', '(pato.Y() + pato.Height() * 0.68)'
D_VELHO = 'max(alvo.dist_min, (mira_x - bocal_x) * mira_lado * cos(mira_a) + (mira_y - bocal_y) * sin(mira_a))'
X_VELHO, Y_VELHO = ('bocal_x + mira_lado * cos(mira_a) * alvo.d - alvo.Width() * .5',
                    'bocal_y + sin(mira_a) * alvo.d - alvo.Height() * .5')
X_NOVO = f'{PX} + (mira_x - {PX}) * cos(alvo.giro) - (mira_y - {PY}) * sin(alvo.giro) - alvo.Width() * .5'
Y_NOVO = f'{PY} + (mira_x - {PX}) * sin(alvo.giro) + (mira_y - {PY}) * cos(alvo.giro) - alvo.Height() * .5'
GIRO = '-mira_lado * ToRad(recuo)'


def migra(d):
    ev_ = folha(d, 'Jogador')['events']
    e = next(e for e in todos(ev_) if any(a['type']['value'] == 'SetXY' and a['parameters'][0] == 'alvo'
                                          for a in e.get('actions') or []))
    acoes = e['actions']
    k_d = next(i for i, a in enumerate(acoes)
               if a['type']['value'] == 'SetNumberObjectVariable' and a['parameters'][:2] == ['alvo', 'd'])
    xy = next(a for a in acoes if a['type']['value'] == 'SetXY' and a['parameters'][0] == 'alvo')
    if acoes[k_d]['parameters'][3] != D_VELHO or (xy['parameters'][2], xy['parameters'][4]) != (X_VELHO, Y_VELHO):
        sys.exit('o alvo foi mudado no GDevelop; não mexo:\n  %s\n  %s\n  %s'
                 % (acoes[k_d]['parameters'][3], xy['parameters'][2], xy['parameters'][4]))
    acoes[k_d] = X('SetNumberObjectVariable', 'alvo', 'giro', '=', GIRO)
    xy['parameters'][2], xy['parameters'][4] = X_NOVO, Y_NOVO

    obj = objeto(d, 'alvo')
    poe_vars(Ids('t222'), obj['variables'], 'alvo', [('giro', 0)])
    texto = json.dumps(d)
    obj['variables'] = [v for v in obj['variables']
                        if not (v['name'] in ('dist_min', 'd') and f'alvo.{v["name"]}' not in texto)]


if __name__ == '__main__':
    roda(migra, lambda d: 'alvo.giro' in json.dumps(d), 't222')
