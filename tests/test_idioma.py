"""Jogo em inglês fora do Brasil (tools/t254_idioma.py): folha Idioma em todas as cenas, traduções em traducao_en,
nomes dos jogadores fora da tradução e o servidor respondendo o país em /pais."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class Idioma(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.g = {v['name']: v for v in cls.d['variables']}

    def test_folha_em_todas_as_cenas(self):
        for L in self.d['layouts']:
            self.assertEqual(L['events'][0].get('target'), 'Idioma', L['name'])
        js = '\n'.join(m.folha(self.d, 'Idioma')['events'][0]['inlineCode'])
        self.assertIn('url + "/pais"', js)
        self.assertIn('gdjs.TextRuntimeObjectRenderer', js)
        self.assertIn('o.__semTraducao ? o._str', js)

    def test_variaveis(self):
        self.assertEqual(self.g['idioma_paises_pt']['value'], 'BR')
        self.assertIn('idioma_forcar', self.g)
        self.assertIn('idioma_espera', self.g)
        pares = [{c['name']: c['value'] for c in t['children']} for t in self.g['traducao_en']['children']]
        self.assertGreater(len(pares), 80)
        self.assertTrue(all(p['pt'] and p['en'] for p in pares))
        pts = [p['pt'].upper() for p in pares]
        self.assertEqual(len(pts), len(set(pts)))

    def test_tudo_que_aparece_tem_traducao(self):
        pts = {c['value'].upper() for t in self.g['traducao_en']['children'] for c in t['children'] if c['name'] == 'pt'}
        cat = [{c['name']: c.get('value') for c in t['children']} for t in self.g['loja_catalogo']['children']]
        for item in cat:
            self.assertIn(item['nome'].upper(), pts)
            self.assertIn(item['descricao'].upper(), pts)
        for nome in ('PISTOLA', 'DOZE', 'LANCA-GRANADAS', 'PURGATORIO', 'PARAISO', 'CONCLUIDO', 'MAIS RAPIDOS', 'SEU RECORDE'):
            self.assertIn(nome, pts)

    def test_nomes_dos_jogadores_nao_traduzem(self):
        for evs in (m.folha(self.d, 'Hubs')['events'], m.cena(self.d, 'Resultado')['events']):
            self.assertIn('.__semTraducao = true', json.dumps(evs))

    def test_servidor_responde_o_pais(self):
        idx = open(os.path.join(RAIZ, 'servidor', 'src', 'index.js'), encoding='utf-8').read()
        self.assertIn("url.pathname.endsWith('/pais')", idx)


if __name__ == '__main__':
    unittest.main()
