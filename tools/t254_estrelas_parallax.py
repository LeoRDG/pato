"""Tarefa 254: estrelas do chefe final com parallax de verdade.
Antes todas as estrelas andavam com a mesma velocidade (deus.estrela_parallax) enquanto a câmera sobe, como uma folha
só. Agora cada estrela ganha uma profundidade (estrela.prof, 0 = longe, 1 = perto), sorteada ao ser criada:
- velocidade: deus.estrela_parallax vezes um fator que vai de estrela_prof_longe (0.45) a estrela_prof_perto (2.1);
- tamanho: de estrela_escala_longe (0.7) a estrela_escala_perto (1.3);
- brilho: as de longe ficam com estrela_brilho_longe (0.85) do brilho sorteado, as de perto com o brilho inteiro;
- estrela_prof_curva (2): pow(RandomFloat(1), curva), então há mais estrelas longe do que perto.
deus.estrela_parallax continua sendo o controle geral. Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t254_estrelas_parallax.py
"""
from gd_mig import *

ids = Ids('t254')
VARS_DEUS = [('estrela_prof_longe', 0.45), ('estrela_prof_perto', 2.1), ('estrela_prof_curva', 2),
             ('estrela_escala_longe', 0.7), ('estrela_escala_perto', 1.3), ('estrela_brilho_longe', 0.85)]

PROF = 'estrela.prof'
VELHO = '(luta_y0 - CameraCenterY("", 0)) * deus.estrela_parallax + '
NOVO = ('(luta_y0 - CameraCenterY("", 0)) * deus.estrela_parallax * (deus.estrela_prof_longe + '
        f'(deus.estrela_prof_perto - deus.estrela_prof_longe) * {PROF}) + ')


def estrelas(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')


def migra(d):
    est = objeto(d, 'estrela')
    poe_vars(ids, est['variables'], 'estrela', [('prof', 0)])
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)

    evs = list(todos(estrelas(d)['events']))
    # criação: sorteia a profundidade, o tamanho e o brilho de cada estrela
    (cria,) = [e for e in evs if any(a['type']['value'] == 'Create' and a['parameters'][1] == 'estrela'
                                     for a in e.get('actions', []))]
    cria['actions'] += [
        setn('estrela', 'prof', '=', 'pow(RandomFloat(1), deus.estrela_prof_curva)'),
        setn('estrela', 'brilho', '*', f'deus.estrela_brilho_longe + (1 - deus.estrela_brilho_longe) * {PROF}'),
        X('ScalableCapability::ScalableBehavior::SetValue', 'estrela', 'Scale', '=',
          f'deus.estrela_escala_longe + (deus.estrela_escala_perto - deus.estrela_escala_longe) * {PROF}'),
    ]
    # posição: a velocidade do parallax depende da profundidade
    (pos,) = [a for e in evs for a in e.get('actions', [])
              if a['type']['value'] == 'SetNumberObjectVariable' and a['parameters'][:3] == ['estrela', 'y_', '=']
              and 'luta_y0' in a['parameters'][3]]
    assert pos['parameters'][3].count(VELHO) == 1, pos['parameters'][3]
    pos['parameters'][3] = pos['parameters'][3].replace(VELHO, NOVO)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'prof' for v in objeto(d, 'estrela')['variables']), 't254')
