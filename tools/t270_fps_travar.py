"""Tarefa 270: chave de teste para travar o limite de quadros.
desempenho.fps_travar > 0 fixa o limite de quadros (maxFPS) nesse valor, no PC e no celular, por cima do divisor do
monitor (t267) e do fps_max_celular; 0 desliga. Entrou com 30 para o usuário testar o jogo a 30 fps e voltou
para 0 depois do teste (o script agora põe 0). Com o minFPS do projeto em 30 (t269), a 30 fps o jogo continua na velocidade certa.
Como o navegador só desenha nos quadros do monitor, o valor real cai no quadro seguinte (30 num monitor de 60 Hz;
uns 33 num de 165 Hz).
Variável que já existir fica com o valor atual.
Rodar uma vez:  python3 tools/t270_fps_travar.py
"""
from gd_mig import *

ids = Ids('t270')
MARCA = '// Trava para teste (t270)'
LINHAS = ['  ' + MARCA + ': desempenho.fps_travar > 0 fixa o limite de quadros nesse valor, em qualquer aparelho.',
          '  if (num("fps_travar") > 0) jogo.setMaximumFps(num("fps_travar"));']


def script(d):
    g = acha(folha(d, 'Combate')['events'], 'Desempenho (celular)')
    (e,) = [e for e in g['events'] if e['type'].endswith('JsCode') and '// Taxa de quadros (t267)' in e['inlineCode'][1]]
    return e


def migra(d):
    desempenho = next(v for v in d['variables'] if v['name'] == 'desempenho')
    poe_vars(ids, desempenho['children'], 'desempenho', [('fps_travar', 0)])
    L = script(d)['inlineCode']
    assert L[-1].startswith('} catch') and L[-2] == '  }', L[-2:]
    L[-1:-1] = LINHAS


if __name__ == '__main__':
    roda(migra, lambda d: MARCA in json.dumps(script(d), ensure_ascii=False), 't270')
