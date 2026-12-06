"""Tarefa 301: o buraco negro está a uma profundidade (z) e só puxa as estrelas dessa profundidade.
Estrelas bem mais perto ou bem mais longe (estrela.prof fora de buraco_prof +- buraco_prof_larg) não são capturadas pela gravidade
(entram nem na reciclagem), só são deformadas pela lente do shader, que age em toda a camada.
Variáveis do deus: buraco_prof (0.5, na escala 0..1 de estrela.prof) e buraco_prof_larg (0.2).
Rodar uma vez:  python3 tools/t301_buracos_de_fundo_profundidade.py
"""
from gd_mig import *


def prof():
    return [num('estrela', 'prof', '>', 'deus.buraco_prof - deus.buraco_prof_larg'),
            num('estrela', 'prof', '<', 'deus.buraco_prof + deus.buraco_prof_larg')]


def migra(d):
    ids = Ids('t301')
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', [('buraco_prof', 0.5), ('buraco_prof_larg', 0.2)])
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    n = 0
    for e in todos(est):
        for s in e.get('events', []):
            c = s.get('conditions', [])
            alvo = (len(c) == 1 and c[0]['parameters'][:3] == ['estrela', 'gr', '<'] and c[0]['parameters'][3] == 'deus.buraco_alcance') \
                or (len(c) == 2 and c[0]['parameters'][:3] == ['estrela', 'gdx', '<'] and c[0]['parameters'][3] == 'deus.buraco_alcance') \
                or (len(c) == 1 and c[0]['parameters'][:3] == ['estrela', 'gdx', '>'] and c[0]['parameters'][3] == 'deus.estrela_margem')
            if alvo:
                c += prof()
                n += 1
    assert n == 3, n


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_prof' for v in objeto(d, 'deus')['variables']), 't301')
