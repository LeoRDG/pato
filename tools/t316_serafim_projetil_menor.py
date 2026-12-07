"""Tarefa 316: os projéteis de luz do Serafim estavam enormes e muito brilhantes: só o Deus aplicava a escala (aneis_escala *
projetil_img_k = 0.25) e o Serafim usava a imagem de 324 px inteira. O Serafim ganha as variáveis luz_escala (0.14, escala do
projétil) e luz_op (150, opacidade 0-255), aplicadas ao criar cada projétil (a máscara de colisão escala junto).
Rodar uma vez:  python3 tools/t316_serafim_projetil_menor.py
"""
from gd_mig import *


def migra(d):
    ids = Ids('t316')
    poe_vars(ids, objeto(d, 'serafim')['variables'], 'serafim', [('luz_escala', 0.14), ('luz_op', 150)])
    ev_ = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Serafim (padrões de luz)')['events'], '') if False else None
    achados = []
    for e in todos(folha(d, 'InimigosParaiso')['events']):
        acts = e.get('actions', [])
        if any(a['type']['value'].endswith('AnimatableBehavior::SetName') and a['parameters'][0] == 'projetil_inimigo' and a['parameters'][3] == '"luz"' for a in acts) \
                and any('serafim.luz_dano' in a['parameters'][-1] for a in acts if a['parameters'][:1] == ['projetil_inimigo']):
            achados.append(e)
    assert len(achados) == 1, len(achados)
    acts = achados[0]['actions']
    i = next(k for k, a in enumerate(acts) if a['type']['value'].endswith('AnimatableBehavior::SetName'))
    acts[i:i] = [X('ScalableCapability::ScalableBehavior::SetValue', 'projetil_inimigo', 'Scale', '=', 'serafim.luz_escala'),
                 X('OpacityCapability::OpacityBehavior::SetValue', 'projetil_inimigo', 'Opacity', '=', 'serafim.luz_op')]


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'luz_escala' for v in objeto(d, 'serafim')['variables']), 't316')
