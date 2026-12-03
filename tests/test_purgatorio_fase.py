"""Fase do Purgatório (tools/t72_purgatorio_fase.py): cena, eventos, variáveis e um caminho do começo até o cume."""
import json, math, os, unittest
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from folhas import folha, inimigos_todos
from collections import deque

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = 64


def tiles(inst):
    """Tiles de uma instância de tile map; uma recém-posta no editor e ainda não pintada não tem nenhum."""
    valor = next((p['value'] for p in inst['stringProperties'] if p['name'] == 'tilemap'), None)
    return json.loads(valor)['layers'][0]['tiles'] if valor else []


class Purgatorio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.cena = next(l for l in cls.d['layouts'] if l['name'] == 'Purgatorio')
        cls.obj = {o['name']: o for o in cls.d['objects']}
        cls.var = {v['name']: v['value'] for v in cls.cena['variables']}
        cls.pato = next(i for i in cls.cena['instances'] if i['name'] == 'pato')
        # células sólidas e de tronco, em coordenadas de tile do mundo
        cls.solido, cls.tronco = set(), set()
        for i in cls.cena['instances']:
            if i.get('layer', '') != '' or i['name'] not in ('tiles_purgatorio', 'tiles_purgatorio_ponte'):
                continue
            hit = {int(x) for x in cls.obj[i['name']]['content']['tilesWithHitBox'].split(',') if x}
            alvo = cls.solido if i['name'] == 'tiles_purgatorio' else cls.tronco
            for r, linha in enumerate(tiles(i)):
                for c, t in enumerate(linha):
                    if t in hit:
                        alvo.add((round(i['x'] / T) + c, round(i['y'] / T) + r))
        # rodas: o tronco passa por todo o círculo, então cada ponto dele vale como um tronco parado (dá para esperar)
        # cada roda é uma pedra (plataforma_radial_eixo) com raio, vel_ang, quantidade, angulo e escala
        cls.rodas = []
        padrao = {v['name']: v['value'] for v in cls.obj['plataforma_radial_eixo']['variables']}
        ancora0 = next(v['value'] for v in cls.obj['plataforma_radial']['variables'] if v['name'] == 'ancora_y')
        for i in cls.cena['instances']:
            if i['name'] != 'plataforma_radial_eixo':
                continue
            v = dict(padrao, **{x['name']: x['value'] for x in i['initialVariables']})
            v['cx'], v['cy'] = i['x'] + 28, i['y'] + 28                    # centro da pedra (56 x 56)
            v['larg'], v['ancora'] = 192 * v['escala'], ancora0 * v['escala']
            cls.rodas.append(v)
        for v in cls.rodas:
            larg, ancora = v['larg'], v['ancora']
            for g in range(0, 360, 5):
                x0 = v['cx'] + v['raio'] * math.cos(math.radians(g)) - larg / 2
                topo = v['cy'] + v['raio'] * math.sin(math.radians(g)) - ancora + 4 * larg / 192
                for c in range(math.floor((x0 + 8) / T), math.floor((x0 + larg - 8) / T) + 1):
                    cls.tronco.add((c, math.floor(topo / T)))
        # lajes que somem voltam depois de sumida s: para o caminho valem como troncos parados
        cls.lajes = [i for i in cls.cena['instances'] if i['name'] == 'plataforma_some']
        for i in cls.lajes:
            for c in range(math.floor((i['x'] + 8) / T), math.floor((i['x'] + 192 - 8) / T) + 1):
                cls.tronco.add((c, math.floor((i['y'] + 2) / T)))
        cls.acidos = [i for i in cls.cena['instances'] if i['name'] == 'acido']

    def test_cena_logo_depois_do_inferno_com_os_eventos_comuns(self):
        nomes = [l['name'] for l in self.d['layouts']]
        self.assertEqual(nomes.index('Purgatorio'), nomes.index('Inferno') + 1)
        links = [e['target'] for e in self.cena['events'] if e['type'] == 'BuiltinCommonInstructions::Link' and e['target'] != 'Idioma']  # Idioma: t254
        self.assertEqual(links, ['Jogador', 'Inimigos', 'InimigosPurgatorio', 'Combate', 'HUD', 'CenarioPurgatorio', 'Portais', 'Musica'])  # Musica: t209
        self.assertEqual([c['name'] for c in self.cena['layers']], ['Fundo', '', 'HUD'])
        presentes = {i['name'] for i in self.cena['instances']}
        self.assertLessEqual({'pato', 'alvo', 'hud_vida_fill', 'hud_moeda', 'moedas', 'municao', 'hud_tempo'}, presentes)
        self.assertNotIn('demonio_chefe', presentes)
        uuids = [i['persistentUuid'] for l in self.d['layouts'] for i in l['instances']]
        self.assertEqual(len(uuids), len(set(uuids)))

    def test_moedas_flutuam_fora_do_terreno(self):
        moedas = [i for i in self.cena['instances'] if i['name'] == 'moeda']
        self.assertGreaterEqual(len(moedas), 20)
        for m in moedas:
            self.assertIn({'name': 'tem_gravidade', 'value': False},
                          [{k: v[k] for k in ('name', 'value')} for v in m['initialVariables']])
            c, r = int((m['x'] + m['width'] / 2) // T), int((m['y'] + m['height'] / 2) // T)
            self.assertNotIn((c, r), self.solido)

if __name__ == '__main__':
    unittest.main()
