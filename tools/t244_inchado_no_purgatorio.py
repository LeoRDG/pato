"""Tarefa 244: o condenado inchado sai do Inferno e vai para o Purgatório.
1. Os 4 inchados da cena Inferno saem; entram 4 na cena Purgatorio, no chão, a 350-600 px dos inimigos de terra que
   já estavam lá (posições testadas no jogo: caem e ficam no chão onde nasceram).
2. O grupo de eventos "Condenado inchado (bolsa de bile)" passa da folha InimigosInferno para a InimigosPurgatorio
   (logo depois do Sapo). A cena Teste liga as duas folhas e continua com o dela.
Rodar uma vez:  python3 tools/t244_inchado_no_purgatorio.py
"""
from gd_mig import *

ids = Ids('t244')
GRUPO = 'Condenado inchado (bolsa de bile)'
# (x, y) do canto de cima do inchado (212 x 212), já apoiado no chão
POSICOES = [(2230, -724), (1630, -2580), (1612, -5140), (-420, -9620)]


def migra(d):
    inf = folha(d, 'InimigosInferno')['events']
    pur = folha(d, 'InimigosPurgatorio')['events']
    g = next(e for e in inf if e.get('name') == GRUPO)
    inf.remove(g)
    i = next(k for k, e in enumerate(pur) if e.get('name', '').startswith('Sapo'))
    pur.insert(i + 1, g)

    cena(d, 'Inferno')['instances'] = [x for x in cena(d, 'Inferno')['instances'] if x['name'] != 'condenado_inchado']
    P = cena(d, 'Purgatorio')['instances']
    z = next(x['zOrder'] for x in P if x['name'] == 'pigman')
    for k, (x, y) in enumerate(POSICOES):
        P.append(inst(ids, 'condenado_inchado', f'purgatorio/{k}', x, y, z, w=212, h=212))


if __name__ == '__main__':
    roda(migra, lambda d: any(e.get('name') == GRUPO for e in folha(d, 'InimigosPurgatorio')['events']), 't244')
