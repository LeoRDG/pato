"""Tarefa 253: país do jogador nos placares globais.
O servidor (servidor/) passa a guardar o país de onde cada corrida foi enviada (request.cf.country, código ISO de
2 letras) e a devolver em cada linha do placar (pais, '' se não souber). O placar em cima do portal do hub e a tela de
resultado mostram o código (BR, US...) logo depois do nome, menor e na cor ui_cor_dim. Variáveis novas:
hub_placar.pais_tam / pais_gap e fim_tela.pais_tam / pais_gap (as que já existirem ficam com o valor atual).
Rodar uma vez:  python3 tools/t253_placar_pais.py
"""
from gd_mig import *

ids = Ids('t253')
VARS = {'hub_placar': [('pais_tam', 16), ('pais_gap', 8)], 'fim_tela': [('pais_tam', 18), ('pais_gap', 10)]}

# (código, linha antiga, linha nova): o país vai num texto próprio depois do nome; sem país o texto some
HUB = [
    ('      const linha = (k, a, b, v, c1, c2) => {',
     '      const linha = (k, a, b, v, c1, c2, pais) => {'),
    ('        txt(id + "_n" + k, b, bx + pad + n("col_nome_x"), yy, n("tam_linha"), c1);',
     '        const on = txt(id + "_n" + k, b, bx + pad + n("col_nome_x"), yy, n("tam_linha"), c1);\n'
     '        // país (t253): código de 2 letras depois do nome, alinhado pela base\n'
     '        if (pais) txt(id + "_c" + k, pais, on.getX() + on.getWidth() + n("pais_gap"), yy + n("tam_linha") - n("pais_tam"), n("pais_tam"), cor("ui_cor_dim"));'),
    ('        linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"));',
     '        linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"), l.pais);'),
]
FIM = [
    ('    const linha = (k, a, b, c, corLinha, corPos) => {',
     '    const linha = (k, a, b, c, corLinha, corPos, pais) => {'),
    ('      txt(id + "_n" + k, b, x0 + n("col_nome_x"), yy, n("tam_linha"), corLinha);',
     '      const on = txt(id + "_n" + k, b, x0 + n("col_nome_x"), yy, n("tam_linha"), corLinha);\n'
     '      // país (t253): código de 2 letras depois do nome, alinhado pela base\n'
     '      if (pais) txt(id + "_c" + k, pais, on.getX() + on.getWidth() + n("pais_gap"), yy + n("tam_linha") - n("pais_tam"), n("pais_tam"), cor("ui_cor_dim"));'),
    ('      linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"));',
     '      linha(i, "#" + l.posicao, l.nome, valor(l), eu ? cor("ui_cor_ouro") : cor("ui_cor_texto"), eu ? cor("ui_cor_ouro") : cor("ui_cor_dim"), l.pais);'),
]


def js(evs, marca):
    return next(e for e in todos(evs) if e['type'].endswith('JsCode') and marca in '\n'.join(e['inlineCode']))


def troca(e, pares):
    linhas = e['inlineCode']
    for velha, nova in pares:
        assert linhas.count(velha) == 1, velha
        i = linhas.index(velha)
        linhas[i:i + 1] = nova.split('\n')


def eventos(d):
    return (js(folha(d, 'Hubs')['events'], 'Placar no portal (t206)'),
            js(cena(d, 'Resultado')['events'], 'Tela de resultado (t203)'))


def migra(d):
    hub, fim = eventos(d)
    troca(hub, HUB)
    troca(fim, FIM)
    for nome, pares in VARS.items():
        v = next(x for x in d['variables'] if x['name'] == nome)
        poe_vars(ids, v['children'], nome, pares)


if __name__ == '__main__':
    roda(migra, lambda d: any('t253' in '\n'.join(e['inlineCode']) for e in eventos(d)), 't253')
