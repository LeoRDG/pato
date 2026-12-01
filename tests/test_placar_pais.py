"""País do jogador nos placares (tools/t253_placar_pais.py + servidor/): o servidor devolve pais em cada linha e o hub,
a tela de resultado e a apresentação mostram o código depois do nome."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class PlacarPais(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def js(self, evs, marca):
        return next('\n'.join(e['inlineCode']) for e in m.todos(evs) if e['type'].endswith('JsCode') and marca in '\n'.join(e['inlineCode']))

    def test_hub_e_resultado_mostram_o_pais(self):
        for js in (self.js(m.folha(self.d, 'Hubs')['events'], 'Placar no portal'), self.js(m.cena(self.d, 'Resultado')['events'], 'Tela de resultado')):
            self.assertIn('l.pais);', js)
            self.assertIn('if (pais) txt(id + "_c" + k, pais,', js)
            self.assertIn('n("pais_gap")', js)

    def test_numeros_em_variaveis(self):
        g = {v['name']: {c['name'] for c in v['children']} for v in self.d['variables'] if v['name'] in ('hub_placar', 'fim_tela')}
        for nome in ('hub_placar', 'fim_tela'):
            self.assertTrue({'pais_tam', 'pais_gap'} <= g[nome], nome)

    def test_servidor_guarda_e_devolve(self):
        idx = open(os.path.join(RAIZ, 'servidor', 'src', 'index.js'), encoding='utf-8').read()
        self.assertIn('req.cf?.country', idx)
        self.assertEqual(idx.count('SELECT nome, pais,'), 2)
        for f in ('schema.sql', 'migrations/0002_moderacao.sql'):
            self.assertIn('pais', open(os.path.join(RAIZ, 'servidor', f), encoding='utf-8').read(), f)

    def test_apresentacao(self):
        self.assertIn("p.className = 'pais'", open(os.path.join(RAIZ, 'ci', 'slides', 'index.html'), encoding='utf-8').read())


if __name__ == '__main__':
    unittest.main()
