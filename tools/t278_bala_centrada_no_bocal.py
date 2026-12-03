"""Tarefa 278: a bala nasce junto do pato e sai pela boca do cano, em vez de nascer na boca.

A extensão FireBullet cria a bala pelo canto superior esquerdo do sprite em (bocal_x, bocal_y). Com arma comprida e
inimigo colado no pato, nascer na boca já era depois do inimigo. No evento que inicia cada bala (iniciado = False) ela é
posta na linha do cano, com a traseira no ombro do pato (pato.tiro_ombro_frac, o mesmo ponto de rcx/rcy da t195) e na
altura do cano e atrás da arma (z = Arma.ZOrder() - 1), antes de guardar ox/oy/px/py. Daí ela anda pela linha da mira e passa pela boca; a varredura da t195
(do ombro até a bala) acerta o que estiver no caminho.
Rodar uma vez:  python3 tools/t278_bala_centrada_no_bocal.py
"""
from gd_mig import *

NOVA = X('SetXY', 'projetil', '=', 'bocal_x - mira_lado * cos(mira_a) * max(0, (bocal_x - pato.CenterX()) * mira_lado * cos(mira_a) + (bocal_y - (pato.Y() + pato.Height() * pato.tiro_ombro_frac)) * sin(mira_a)) + mira_lado * cos(mira_a) * projetil.Width() / 2 - projetil.Width() / 2', '=', 'bocal_y - sin(mira_a) * max(0, (bocal_x - pato.CenterX()) * mira_lado * cos(mira_a) + (bocal_y - (pato.Y() + pato.Height() * pato.tiro_ombro_frac)) * sin(mira_a)) + sin(mira_a) * projetil.Width() / 2 - projetil.Height() / 2')
Z = X('SetZOrder', 'projetil', '=', 'Arma.ZOrder() - 1')  # atrás da arma (que fica em pato.ZOrder() - 2)


def migra(d):
    balas = acha(folha(d, 'Combate')['events'], 'Balas (alcance, queda e perfuração)')
    ini = balas['events'][0]
    assert '"iniciado", "False"' in json.dumps(ini['conditions'])
    k = next(i for i, a in enumerate(ini['actions']) if a['parameters'][:2] == ['projetil', 'ox'])
    ini['actions'][k:k] = [NOVA, Z]


def ja(d):
    balas = acha(folha(d, 'Combate')['events'], 'Balas (alcance, queda e perfuração)')
    return NOVA in balas['events'][0]['actions']


if __name__ == '__main__':
    roda(migra, ja, 't278')
