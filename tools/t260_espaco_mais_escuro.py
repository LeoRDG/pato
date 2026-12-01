"""Tarefa 260: o espaço do chefe final mais preto.
A arte bg_espaco já é quase preta (8;8;24), mas o fundo ainda saía azulado. Conforme o céu vira espaço (opacidade do
bg_espaco), o brilho do efeito "Menos vibrante" da camada Fundo cai de 1 até bg_espaco.escurece (0.35):
brilho = 1 - (1 - escurece) * bg_espaco.Opacity() / bg_espaco.opacidade_max, só durante a luta. No céu claro nada muda. As estrelas ficam na camada
Estrelas e não escurecem.
Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t260_espaco_mais_escuro.py
"""
from gd_mig import *

ids = Ids('t260')


def grupo(d):
    return acha(cena(d, 'Paraiso')['events'], 'Céu para o espaço')


def migra(d):
    poe_vars(ids, objeto(d, 'bg_espaco')['variables'], 'bg_espaco', [('escurece', 0.35)])
    grupo(d)['events'].append(ev(
        [cbol('luta', True), X('SceneInstancesCount', '', 'bg_espaco', '>', '0')],
        [X('SetLayerEffectParameter', '', '"Fundo"', '"Menos vibrante"', '"brightness"',
           '1 - (1 - bg_espaco.escurece) * bg_espaco.Opacity() / bg_espaco.opacidade_max')]))


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'escurece' for v in objeto(d, 'bg_espaco')['variables']), 't260')
