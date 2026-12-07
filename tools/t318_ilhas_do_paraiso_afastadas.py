"""Tarefa 318: as ilhas do Paraíso estavam coladas (vãos de 1 a 7 blocos): dava para ir de uma a outra só pulando. Os vãos entre
ilhas passam a ter ILHA_VAOS blocos de 64 px (de 8 a 13, variando), mais do que o pulo com pulo no ar alcança (7 blocos) e menos do que pulo + dash (o dash anda ~400 px).
A ilha da luta com o Deus (a última) fica onde está, para não mexer em nada da arena; as outras andam para a esquerda. Os três
mapas de blocos (tiles_ceu, _decor, _ponte) crescem para a esquerda (dimX e x da instância) e tudo o que estava sobre as ilhas
(moedas, inimigos, correntes, rodas, o pato) anda junto com a sua ilha; o que estava dentro de um vão é esticado junto com ele.
Rodar uma vez:  python3 tools/t318_ilhas_do_paraiso_afastadas.py
"""
import json
from gd_mig import *

# vão de cada par de ilhas, em blocos (todos passam de 7, o que o pulo com pulo no ar alcança, e cabem no pulo + dash, ~15)
ILHA_VAOS = [8, 12, 9, 13, 8, 11, 10, 13, 9, 12, 8, 11, 10]
MAPAS = ('tiles_ceu', 'tiles_ceu_decor', 'tiles_ceu_ponte')
FIXOS = ('hud_', 'dano_feedback', 'laser', 'alvo_hud')


def migra(d):
    cena = next(l for l in d['layouts'] if l['name'] == 'Paraiso')
    inst = {i['name']: i for i in cena['instances'] if i['name'] in MAPAS}
    mapas = {n: json.loads(i['stringProperties'][0]['value']) for n, i in inst.items()}
    dimx, dimy = mapas['tiles_ceu']['dimX'], mapas['tiles_ceu']['dimY']
    ocupada = [any(m['layers'][0]['tiles'][y][x] >= 0 for m in mapas.values() for y in range(dimy)) for x in range(dimx)]
    ilhas, x = [], 0                                 # faixas de colunas ocupadas, separadas por colunas vazias
    while x < dimx:
        if ocupada[x]:
            a = x
            while x + 1 < dimx and ocupada[x + 1]:
                x += 1
            ilhas.append((a, x))
        x += 1
    assert len(ilhas) == 14, ilhas
    vao_novo = [max(ilhas[i + 1][0] - ilhas[i][1] - 1, ILHA_VAOS[i]) for i in range(len(ilhas) - 1)]
    vao_velho = [ilhas[i + 1][0] - ilhas[i][1] - 1 for i in range(len(ilhas) - 1)]
    S = [0] * len(ilhas)                              # blocos que cada ilha anda para a esquerda
    for i in range(len(ilhas) - 2, -1, -1):
        S[i] = S[i + 1] + vao_novo[i] - vao_velho[i]
    extra = S[0]

    def novo_x(px):                                   # posição no mundo (px), antes -> depois
        c = px / 64
        if c < ilhas[0][0]:
            return px - S[0] * 64
        for i, (a, b) in enumerate(ilhas):
            if a <= c < b + 1:
                return px - S[i] * 64
            if i + 1 < len(ilhas) and b + 1 <= c < ilhas[i + 1][0]:
                ini, fim = (b + 1) * 64, ilhas[i + 1][0] * 64
                ini2, fim2 = ini - S[i] * 64, fim - S[i + 1] * 64
                return ini2 + (px - ini) * (fim2 - ini2) / (fim - ini)
        return px

    # mapas de blocos: coluna c da ilha i vai para c + extra - S[i]; a instância anda extra blocos para a esquerda
    for n, m in mapas.items():
        for L in m['layers']:
            velho = L['tiles']
            novo = [[-1] * (dimx + extra) for _ in range(dimy)]
            for i, (a, b) in enumerate(ilhas):
                for y in range(dimy):
                    for c in range(a, b + 1):
                        novo[y][c + extra - S[i]] = velho[y][c]
            L['tiles'] = novo
        m['dimX'] = dimx + extra
        inst[n]['stringProperties'][0]['value'] = json.dumps(m, separators=(',', ':'))
        inst[n]['x'] = inst[n]['x'] - extra * 64
    for i in cena['instances']:
        if i['name'] in MAPAS or i['layer'] != '' or i['name'].startswith(FIXOS) or i['name'] in ('alvo', 'bg_paraiso_nuvens', 'bg_paraiso_rosa'):
            continue
        i['x'] = novo_x(i['x'])
    for i in cena['instances']:
        if i['name'] == 'alvo':
            i['x'] = novo_x(i['x'])
    return ilhas, S, extra


if __name__ == '__main__':
    roda(migra, lambda d: any(json.loads(i['stringProperties'][0]['value'])['dimX'] > 190 for l in d['layouts'] if l['name'] == 'Paraiso' for i in l['instances'] if i['name'] == 'tiles_ceu'), 't318')
