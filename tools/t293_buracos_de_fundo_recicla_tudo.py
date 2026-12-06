"""Tarefa 293: com o alcance de 2400 (t292) as estrelas eram jogadas para fora da tela e o céu ficava vazio.
- buraco_alcance 2400 -> 1100 (só se ainda for 2400): puxa a tela toda, sem pegar estrelas muito longe.
- A reciclagem (t291) vale também para as estrelas em queda (grav) e para saída por cima/baixo: quem passa de estrela_margem fora
  da tela, em x ou em y, volta ao buraco branco (estado "dentro") e sai de novo.
Rodar uma vez:  python3 tools/t293_buracos_de_fundo_recicla_tudo.py
"""
from gd_mig import *


def migra(d):
    for v in objeto(d, 'deus')['variables']:
        if v['name'] == 'buraco_alcance' and v['value'] == 2400:
            v['value'] = 1100
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (rec,) = [e for e in est if any(a['parameters'][:3] == ['estrela', 'gdx', '='] and a['parameters'][3] == 'abs(estrela.x_)' for a in e.get('actions', []))]
    rec['actions'][0]['parameters'][3] = 'max(abs(estrela.x_) - CameraWidth("Estrelas", 0) / 2, abs(estrela.y_) - CameraHeight("Estrelas", 0) / 2)'
    (sub,) = rec['events']
    sub['conditions'][0]['parameters'][3] = 'deus.estrela_margem'
    rec['conditions'] = [c for c in rec['conditions'] if c['parameters'][:2] != ['estrela', 'est']]
    rec['conditions'].append(X('BuiltinCommonInstructions::Or', *[]) | {'subInstructions': [txt('estrela', 'est', ''), txt('estrela', 'est', 'grav')]})


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_alcance' and v['value'] == 1100 for v in objeto(d, 'deus')['variables']), 't293')
