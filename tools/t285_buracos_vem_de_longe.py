"""Tarefa 285: os buracos do Juízo não deslizam mais de fora da tela pelas laterais: eles vêm de longe, como as estrelas
que são puxadas, pequenos perto do ponto de fuga (o centro da câmera) e voando para o lugar final enquanto crescem, como se
viessem na direção de quem joga.
- O ponto de partida é juizo_buraco_origem (0.08) do caminho até o lugar final (dx, dy), na mesma direção: começa quase no centro.
- O progresso (juizo_negro_e / juizo_branco_e) deixa de ser suavizado nas duas pontas e passa a ser t^juizo_buraco_curva (1.8):
  parte devagar e acelera, como se aproximando; o tamanho (de juizo_buraco_tam_ini a 1), a lente e a posição usam o mesmo progresso,
  então a distância andada e o tamanho crescem juntos.
juizo_buraco_entra_margem deixa de ser usada. Variáveis que já existirem ficam com o valor atual.
Rodar uma vez:  python3 tools/t285_buracos_vem_de_longe.py
"""
from gd_mig import *

ids = Ids('t285')
VARS_DEUS = [('juizo_buraco_origem', 0.08), ('juizo_buraco_curva', 1.8)]


def grupo_juizo(d):
    return acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')


def migra(d):
    poe_vars(ids, objeto(d, 'deus')['variables'], 'deus', VARS_DEUS)
    n = 0
    for e in todos(grupo_juizo(d)['events']):
        for a in e.get('actions', []):
            p = a['parameters']
            if p[0] != 'deus' or len(p) < 4:
                continue
            for q in ('negro', 'branco'):
                if p[1] == f'juizo_{q}_e' and f'juizo_{q}_t * deus.juizo_{q}_t' in p[3]:
                    p[3] = f'pow(deus.juizo_{q}_t, deus.juizo_buraco_curva)'
                    n += 1
                elif p[1] == f'juizo_{q}_ox':
                    p[3] = (f'deus.juizo_{q}_dx * (deus.juizo_buraco_origem + (1 - deus.juizo_buraco_origem) * deus.juizo_{q}_e)')
                    n += 1
                elif p[1] == f'juizo_{q}_oy':
                    p[3] = (f'deus.juizo_{q}_dy * (deus.juizo_buraco_origem + (1 - deus.juizo_buraco_origem) * deus.juizo_{q}_e)')
                    n += 1
    assert n == 6, n


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'juizo_buraco_origem' for v in objeto(d, 'deus')['variables']), 't285')
