"""Tarefa 230: Purgatório e Paraíso feitos para quem chega com os upgrades que a fase pede.

Os níveis abrem por fase (t228): no Purgatório dá para ter tudo no nível 2, no Paraíso no nível 3. Com os números de
upgrade da t229, o nível 2 dá em média 1,73x o dano por segundo das armas e 150 de vida; o nível 3, 2,21x e 175.
Os inimigos do Purgatório e do Paraíso eram parecidos com os do Inferno, então quem chegava com os upgrades passava
fácil e quem chegava sem quase não sentia diferença. Agora cada cena tem dois multiplicadores (variáveis de cena):
- fase_vida_inimigos: multiplica a vida de todo inimigo ao nascer (junto com a global vida_inimigos_mult);
- fase_dano_inimigos: multiplica o dano que o pato leva (junto com a global dificuldade_dano).
Valores: Inferno 1 / 1; Purgatório 1,9 / 1,65 (1,73 e 1,5 do nível 2, +10%); Paraíso 2,65 / 2,1 (2,21 e 1,75 do
nível 3, +20%); as outras cenas 1 / 1. Com os upgrades da fase, cada mundo fica um pouco mais difícil que o Inferno sem
upgrades; sem eles, os inimigos aguentam ~2x (Purgatório) e ~2,7x (Paraíso) mais e batem 1,65x e 2,1x mais forte.
Como o multiplicador já faz isso, voltam os reforços avulsos da t229 nos anjos (vida 90 -> 60, querubim.flecha_dano
18 -> 14, serafim.luz_dano 16 -> 12) e deus.vida_chefe_mult vai 2 -> 1 (senão a luta com Deus ficaria ~2,6x mais longa).
Rodar uma vez:  python3 tools/t230_dificuldade_por_fase.py
"""
import uuid
from gd_mig import *

FASE = {'Inferno': (1, 1), 'Purgatorio': (1.9, 1.65), 'Paraiso': (2.65, 2.1)}
VOLTA = [('querubim', 'vida', 90, 60), ('querubim', 'max_vida', 90, 60), ('serafim', 'vida', 90, 60), ('serafim', 'max_vida', 90, 60),
         ('roda_anjo', 'vida', 90, 60), ('roda_anjo', 'max_vida', 90, 60), ('querubim', 'flecha_dano', 18, 14),
         ('serafim', 'luz_dano', 16, 12), ('deus', 'vida_chefe_mult', 2, 1)]


def migra(d):
    for L in d['layouts']:
        tem = {v['name'] for v in L['variables']}
        vida, dano = FASE.get(L['name'], (1, 1))
        for nome, val in (('fase_vida_inimigos', vida), ('fase_dano_inimigos', dano)):
            if nome not in tem:
                L['variables'].append({'name': nome, 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': val})

    n = 0
    for e in todos(folha(d, 'Inimigos')['events']):
        for a in e.get('actions') or []:
            if a['parameters'] == ['Inimigo', 'max_vida', '*', 'GlobalVariable(vida_inimigos_mult)']:
                a['parameters'][3] = 'GlobalVariable(vida_inimigos_mult) * fase_vida_inimigos'
                n += 1
    assert n == 1, n

    n = 0
    for e in todos(folha(d, 'Jogador')['events']):
        for a in (e.get('actions') or []):
            for k, p in enumerate(a['parameters']):
                if '* dificuldade_dano))' in p:
                    a['parameters'][k] = p.replace('* dificuldade_dano))', '* dificuldade_dano * fase_dano_inimigos))')
                    n += 1
    assert n == 2, n

    for obj, nome, velho, novo in VOLTA:
        v = next(x for x in objeto(d, obj)['variables'] if x['name'] == nome)
        if v['value'] == velho:
            v['value'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'fase_vida_inimigos' for L in d['layouts'] for v in L['variables']), 't230')
