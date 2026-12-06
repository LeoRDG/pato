"""Tarefa 304: mais estrelas e poeira estelar de fundo, para o efeito dos buracos aparecer mais.
- estrela_qtd 150 -> 240 (só se ainda for 150).
- Poeira: estrela_poeira_qtd (350) estrelas minúsculas e fracas (tamanho estrela_poeira_tam 0.45, brilho multiplicado por
  estrela_poeira_brilho 0.45), criadas pelo mesmo evento (um segundo Repeat idêntico ao das estrelas, só com esses dois valores);
  elas seguem a mesma rolagem, piscam e sofrem a lente e a gravidade dos buracos como as demais.
Rodar uma vez:  python3 tools/t304_mais_estrelas_e_poeira.py
"""
import copy
import json
from gd_mig import *


def migra(d):
    ids = Ids('t304')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('estrela_poeira_qtd', 350), ('estrela_poeira_tam', 0.45), ('estrela_poeira_brilho', 0.45)])
    for v in deus['variables']:
        if v['name'] == 'estrela_qtd' and v['value'] == 150:
            v['value'] = 240
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (cria,) = [e for e in est if any(c['parameters'][:3] == ['', 'estrela', '='] for c in e.get('conditions', [])) and e.get('events')]
    rep = cria['events'][0]
    pó = copy.deepcopy(rep)
    pó['repeatExpression'] = 'deus.estrela_poeira_qtd'
    acts = pó['actions']
    for a in acts:
        p = a['parameters']
        if p[:3] == ['estrela', 'tam', '=']:
            p[3] = 'deus.estrela_poeira_tam'
    i = next(k for k, a in enumerate(acts) if a['parameters'][:3] == ['estrela', 'brilho', '*'])
    acts.insert(i + 1, setn('estrela', 'brilho', '*', 'deus.estrela_poeira_brilho'))
    cria['events'].append(pó)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'estrela_poeira_qtd' for v in objeto(d, 'deus')['variables']), 't304')
