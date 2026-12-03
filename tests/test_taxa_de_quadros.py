"""Limite de quadros no divisor do monitor e minFPS que acompanha o PC (tools/t267_taxa_de_quadros.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m
import t267_taxa_de_quadros as t


class TaxaDeQuadros(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def test_projeto(self):
        self.assertEqual(self.d['properties']['minFPS'], 30)   # fixo desde a t269
        self.assertEqual(self.d['properties']['maxFPS'], 60)

    def test_variaveis(self):
        dv = {c['name']: c['value'] for c in next(v for v in self.d['variables'] if v['name'] == 'desempenho')['children']}
        for k in ('fps_auto', 'fps_alvo', 'fps_monitor'):
            self.assertIn(k, dv)
        for k in ('fps_min_piso', 'fps_janela', 'fps_folga', 'fps_medido'):   # saíram na t269
            self.assertNotIn(k, dv)

    def test_script_depois_do_celular(self):
        evs = t.bloco(self.d)['events']
        js = [e for e in evs if e['type'].endswith('JsCode')]
        (meu,) = [e for e in js if t.MARCA in e['inlineCode'][1]]
        self.assertGreater(js.index(meu), 0)   # depois do script do celular, que define os limites dele
        self.assertEqual(meu['inlineCode'][0], 'try {')

    def test_limite_no_divisor_do_monitor(self):
        """mesma conta do script: hz / n, o maior que fica em pelo menos 60, e cada quadro cai num quadro do monitor."""
        import math
        for hz, esperado in [(60, 60), (59.94, 59.94), (75, 75), (100, 100), (119.8, 59.9), (120, 60), (144, 72),
                             (165, 82.5), (240, 60)]:
            n = max(1, math.floor(hz / 60 + 0.05))
            lim = hz / n
            self.assertAlmostEqual(lim, esperado, places=2, msg=hz)
            # o laço do GDevelop pula o quadro enquanto 1000/acumulado > maxFPS + 7
            T = 1000 / hz
            acc = T
            while 1000 / acc > lim + 7:
                acc += T
            self.assertLessEqual(acc, 1000 / 60 * 1.01, hz)

    def test_trava_para_teste(self):
        import t270_fps_travar as t270
        dv = {c['name']: c['value'] for c in next(v for v in self.d['variables'] if v['name'] == 'desempenho')['children']}
        self.assertIn('fps_travar', dv)
        L = t270.script(self.d)['inlineCode']
        self.assertEqual(L[-3:-1], t270.LINHAS)   # por último: passa por cima do monitor e do celular


if __name__ == '__main__':
    unittest.main()
