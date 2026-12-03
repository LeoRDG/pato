"""Tarefa 269: o FPS mínimo do projeto vira 30 fixo e sai o ajuste automático do minFPS da t267.
O minFPS não é a taxa que o jogo busca (essa é o maxFPS), e sim o ponto em que o passo de tempo de um quadro deixa
de acompanhar o relógio: com 30, um quadro de até 33 ms anda o tempo certo (delta time), o mesmo passo que o celular
já usa em todo quadro (fps_max_celular 30). Fixo ele vale desde o primeiro quadro e também para um engasgo isolado;
o ajuste da t267 só reagia depois de fps_janela (2 s) e não pegava engasgos. Por isso saem do script da t267 a
medida dos quadros e o ajuste do minFPS, e as variáveis desempenho.fps_min_piso, fps_janela, fps_folga e fps_medido
(o contador da t268 já mostra os fps). Fica o limite de quadros no divisor exato do monitor (fps_auto, fps_alvo,
fps_monitor), que deixa os quadros iguais em monitor de 75/144/165 Hz.
Pedido do usuário. Só tira o que a t267 criou, e só se ainda estiver com o valor que ela pôs.
Rodar uma vez:  python3 tools/t269_min_fps_fixo.py
"""
from gd_mig import *

MARCA_T267 = '// Taxa de quadros (t267)'
MARCA = 'minFPS fixo no projeto (t269)'
SAEM = {'fps_min_piso': 30, 'fps_janela': 2, 'fps_folga': 0.9, 'fps_medido': 0}

# trecho da t267 que sai: medida dos quadros e ajuste do minFPS
VELHO_INI = '    // minFPS: a taxa que o jogo de fato desenhou (quadros parados por carregamento ou aba escondida ficam de fora)'
VELHO_FIM = "      jogo._minFPS = Math.max(num(\"fps_min_piso\"), Math.min(P.minFPS, Math.floor(fps * num(\"fps_folga\"))));"
NOVO = ['    // minFPS: fica o do projeto (' + MARCA + '); só o limite de quadros acompanha o monitor',
        '    jogo._minFPS = P.minFPS;']


def script(d):
    g = acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')
    (e,) = [e for e in g['events'] if e['type'].endswith('JsCode') and MARCA_T267 in e['inlineCode'][1]]
    return e


def migra(d):
    d['properties']['minFPS'] = 30
    e = script(d)
    L = e['inlineCode']
    i, j = L.index(VELHO_INI), L.index(VELHO_FIM)
    assert L[j + 1] == '    }', L[j + 1]
    e['inlineCode'] = L[:i] + NOVO + L[j + 2:]
    e['inlineCode'][1] = e['inlineCode'][1].replace(' e minFPS que acompanha o que o PC consegue.', '.')
    desempenho = next(v for v in d['variables'] if v['name'] == 'desempenho')
    for c in list(desempenho['children']):
        if c['name'] in SAEM:
            assert c['value'] == SAEM[c['name']], f"{c['name']} foi mudado para {c['value']}: não tiro"
            desempenho['children'].remove(c)


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(script(d), ensure_ascii=False), 't269')
