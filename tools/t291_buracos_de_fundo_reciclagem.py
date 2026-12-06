"""Tarefa 291: o vazio de estrelas em volta do buraco negro. Cada estrela caía uma vez e quem pousava fora da tela ficava perdida,
então a região do negro esvaziava e nada a repunha.
Agora uma estrela comum fora da tela em x (além de estrela_margem) volta para o buraco branco (estado "dentro", espera de 0 a
buraco_recicla_max s) e sai de novo em direção ao negro: todas as estrelas ficam em circulação. buraco_alcance 480 -> 620 (só se
ainda for 480) para o negro puxar de mais longe.
Rodar uma vez:  python3 tools/t291_buracos_de_fundo_reciclagem.py
"""
from gd_mig import *


def migra(d):
    ids = Ids('t291')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('buraco_recicla_max', 4)])
    for v in deus['variables']:
        if v['name'] == 'buraco_alcance' and v['value'] == 480:
            v['value'] = 620
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (cap,) = [e for e in est if any(a['parameters'][:3] == ['estrela', 'gr', '='] for a in e.get('actions', []))
              and any(c['parameters'][:3] == ['estrela', 'est', '='] and c['parameters'][3] == '""' for c in e.get('conditions', []))
              and e.get('events')]
    novo = ev([X('SceneInstancesCount', '', 'deus', '>', '0'), bol('deus', 'juizo_ativo', False), txt('estrela', 'est', '')],
              [setn('estrela', 'gdx', '=', 'abs(estrela.x_)')],
              [ev([num('estrela', 'gdx', '>', 'CameraWidth("Estrelas", 0) / 2 + deus.estrela_margem')],
                  [sets('estrela', 'est', 'dentro'), setn('estrela', 'op', '=', '0'),
                   setn('estrela', 'espera', '=', 'RandomFloatInRange(0, deus.buraco_recicla_max)')])])
    est.insert(est.index(cap), novo)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_recicla_max' for v in objeto(d, 'deus')['variables']), 't291')
