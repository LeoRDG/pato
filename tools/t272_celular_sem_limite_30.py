"""Tarefa 272: o celular deixa de ficar preso em 30 fps.
O bloco Desempenho (celular) punha o limite de quadros em desempenho.fps_max_celular (30) a cada quadro, e o script da
t267 pulava o celular. Agora o celular usa o mesmo limite do PC, o maior divisor exato da taxa da tela que fica em pelo
menos fps_alvo (60 Hz -> 60, 90 -> 90, 120 -> 60), e fps_max_celular sai (não fazia mais nada). O mínimo do celular
continua fps_min_celular (o script da t267 não põe mais o minFPS do projeto por cima dele no celular), e fps_travar
continua valendo para os dois.
Pedido do usuário. fps_max_celular só sai se ainda estiver com o valor original (30).
Rodar uma vez:  python3 tools/t272_celular_sem_limite_30.py
"""
from gd_mig import *

MARCA = 'limite do monitor também no celular (t272)'


def scripts(d):
    g = acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')
    js = [e for e in g['events'] if e['type'].endswith('JsCode')]
    cel = next(e for e in js if 'Desempenho (t220)' in e['inlineCode'][0])
    fps = next(e for e in js if '// Taxa de quadros (t267)' in e['inlineCode'][1])
    return cel, fps


def troca(L, velho, novo):
    i = L.index(velho)
    L[i:i + 1] = novo if isinstance(novo, list) else [novo]


def migra(d):
    cel, fps = scripts(d)
    A = cel['inlineCode']
    troca(A, '  // fps: máximo e mínimo do celular (abaixo do mínimo o jogo fica em câmera lenta)',
          '  // fps: mínimo do celular (abaixo dele o jogo fica em câmera lenta); o limite vem da tela, como no PC (t272)')
    troca(A, '  jogo.setMaximumFps(num("fps_max_celular"));', [])
    B = fps['inlineCode']
    troca(B, '  // Números em desempenho.fps_*. O celular fica com o bloco de cima (fps_max_celular / fps_min_celular).',
          '  // Números em desempenho.fps_*. ' + MARCA[0].upper() + MARCA[1:] + '; o mínimo do celular é fps_min_celular.')
    i = B.index('  if (cel) {')
    assert B[i + 1].strip().startswith('// nada a fazer') and B[i + 2] == '  } else if (!bol("fps_auto")) {', B[i:i + 3]
    B[i:i + 3] = ['  if (!bol("fps_auto")) {']
    for k, l in enumerate(B):
        if l.strip() == 'jogo._minFPS = P.minFPS;':
            B[k] = l.replace('P.minFPS;', 'cel ? num("fps_min_celular") : P.minFPS;')
    desempenho = next(v for v in d['variables'] if v['name'] == 'desempenho')
    (m,) = [c for c in desempenho['children'] if c['name'] == 'fps_max_celular']
    assert m['value'] == 30, f'fps_max_celular foi mudado para {m["value"]}: não tiro'
    desempenho['children'].remove(m)


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(scripts(d)[1], ensure_ascii=False), 't272')
