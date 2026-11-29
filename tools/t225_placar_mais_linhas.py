"""Tarefa 225: mais gente nos placares.

O placar em cima do portal no hub mostrava hub_placar.top_n = 5 nomes e a tela de resultado fim_tela.top_n = 8.
O hub passa para 8 com as linhas mais juntas (hub_placar.lin_h 36 -> 30, tam_linha 24 -> 22), porque a caixa cresce
para cima e com mais linhas o título e a dica "[E] ENTRAR" saíam do alto da tela; a tela de resultado passa para 15.
Na tela de resultado, a linha do envio ("PLACAR GLOBAL: #16 NO TEMPO, #4 NOS PONTOS") era mais larga que a coluna
da esquerda e, com a tabela mais comprida, batia nas linhas dela; agora ela quebra em duas no primeiro ": ".
Cada valor só muda se ainda estiver no de antes; se o usuário mudou no GDevelop, fica o dele.
O servidor devolve até 100. Rodar uma vez:  python3 tools/t225_placar_mais_linhas.py
"""
from gd_mig import *

MUDA = [('hub_placar', 'top_n', 5, 8), ('hub_placar', 'lin_h', 36, 30), ('hub_placar', 'tam_linha', 24, 22),
        ('fim_tela', 'top_n', 8, 15)]


def filho(d, nome, k):
    v = next(v for v in d['variables'] if v['name'] == nome)
    return next(c for c in v['children'] if c['name'] == k)


LINHA_VELHA = '  if (estado) txt("estado", estado[0], xe, y, n("tam_linha"), cor(estado[1]));'
LINHA_NOVA = ('  // em duas linhas (antes do ": " e depois), para não entrar na tabela do meio\n'
              '  const quebra = estado ? estado[0].indexOf(": ") : -1;\n'
              '  if (estado) (quebra < 0 ? [estado[0]] : [estado[0].slice(0, quebra + 1), estado[0].slice(quebra + 2)]).forEach((s, i) =>\n'
              '    txt("estado" + (i || ""), s, xe, y + i * n("lin_h"), n("tam_linha"), cor(estado[1])));')


def migra(d):
    achou = 0
    for f in d['externalEvents'] + d['layouts']:
        for e in todos(f['events']):
            if e.get('type') == 'BuiltinCommonInstructions::JsCode' and LINHA_VELHA in e['inlineCode']:
                i = e['inlineCode'].index(LINHA_VELHA)
                e['inlineCode'][i:i + 1] = LINHA_NOVA.split('\n')
                achou += 1
    assert achou == 1, achou
    for nome, k, velho, novo in MUDA:
        c = filho(d, nome, k)
        if c['value'] == velho:
            c['value'] = novo


if __name__ == '__main__':
    roda(migra, lambda d: all(filho(d, n, k)['value'] != v for n, k, v, _ in MUDA), 't225')
