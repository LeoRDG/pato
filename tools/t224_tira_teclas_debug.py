"""Tarefa 224: tira os atalhos de teste F1, X e C do jogo.

- F1 (grupo "Debug (remover antes da entrega)" em Jogador > Upgrades): somava pato.f1_moedas às moedas;
- X (em Jogador > Morte do Pato): matava o pato na hora;
- C (grupo "Teste: C tira vida" em InimigosParaiso > Deus): tirava deus.teste_c_corte da vida de Deus.
Saem os eventos e as variáveis que só eles usavam (pato.f1_moedas, deus.teste_c, deus.teste_c_corte).
Rodar uma vez:  python3 tools/t224_tira_teclas_debug.py
"""
from gd_mig import *

TECLAS = ('"\\"F1\\""', '"\\"x\\""', '"\\"c\\""')


def tecla_debug(e):
    return any(c['type']['value'] == 'KeyFromTextJustPressed' and json.dumps(c['parameters'][1]) in TECLAS
               for c in e.get('conditions') or [])


def tira(evs, nomes_grupo):
    n = 0
    fica = []
    for e in evs:
        if tecla_debug(e) or (e.get('type') == 'BuiltinCommonInstructions::Group' and e.get('name') in nomes_grupo):
            n += 1
            continue
        if e.get('events'):
            n += tira(e['events'], nomes_grupo)
        fica.append(e)
    evs[:] = fica
    return n


def migra(d):
    grupos = ('Debug (remover antes da entrega)', 'Teste: C tira vida')
    n = tira(folha(d, 'Jogador')['events'], grupos) + tira(folha(d, 'InimigosParaiso')['events'], grupos)
    assert n == 3, n
    for nome, vs in (('pato', ('f1_moedas',)), ('deus', ('teste_c', 'teste_c_corte'))):
        o = objeto(d, nome)
        o['variables'] = [v for v in o['variables'] if v['name'] not in vs]
    texto = json.dumps(d)
    for v in ('f1_moedas', 'teste_c'):
        assert v not in texto, v


if __name__ == '__main__':
    roda(migra, lambda d: 'f1_moedas' not in json.dumps(d), 't224')
