"""Tarefa 252: o portal final volta a abrir a tela de resultado.
No evento "Entrar no portal" (folha Portais), os dois caminhos (encostando e com E) pediam Scene(portal.cena) na ação
do evento e só depois, num subevento, Scene("Resultado") para o portal final. Desde a transição de cena (t243) vale a
PRIMEIRA troca pedida no quadro, então o portal final levava direto ao hub e a tela de fim de fase com a pontuação
não aparecia. Agora o Scene(portal.cena) sai da ação e vai para um último subevento, que só roda se o portal não
mandou para o resultado (corrida.concluir falso). Funciona com ou sem a transição.
Rodar uma vez:  python3 tools/t252_portal_final_resultado.py
"""
from gd_mig import *

CENA = X('Scene', '', 'portal.cena', '')


def caminhos(d):
    g = acha(folha(d, 'Portais')['events'], 'Entrar no portal')['events']
    return [e for e in g if any(c['type']['value'] == 'BooleanObjectVariable' and c['parameters'][:2] == ['portal', 'entrar_com_e']
                                for c in e.get('conditions', []))]


def migra(d):
    cs = caminhos(d)
    assert len(cs) == 2, len(cs)
    for e in cs:
        n = len(e['actions'])
        e['actions'] = [a for a in e['actions'] if a != CENA]
        assert len(e['actions']) == n - 1
        e['events'].append(ev([X('BooleanVariable', 'corrida.concluir', 'False', '')], [CENA]))


if __name__ == '__main__':
    roda(migra, lambda d: all(CENA not in e['actions'] for e in caminhos(d)), 't252')
