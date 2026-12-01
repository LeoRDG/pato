"""Lente gravitacional dos buracos do Juízo: shader nas camadas Fundo e Estrelas, a antiga BulgePinch desligada
(tools/t262_lente_gravitacional.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class LenteGravitacional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.j = m.acha(m.acha(m.folha(cls.d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
        (cls.js,) = [e for e in cls.j['events'] if e['type'].endswith('JsCode')]
        cls.code = '\n'.join(cls.js['inlineCode'])
        cls.v = {x['name']: x['value'] for x in m.objeto(cls.d, 'deus')['variables']}

    def test_variaveis(self):
        for n in ('juizo_lente_einstein', 'juizo_lente_sombra', 'juizo_anel_forca', 'juizo_anel_pos', 'juizo_anel_larg',
                  'juizo_anel_cor', 'juizo_branco_lente'):
            self.assertIn(n, self.v, n)
            self.assertIn(f'"{n}"', self.code, n)

    def test_shader_nas_duas_camadas(self):
        self.assertIn('["Fundo", "Estrelas"]', self.code)
        self.assertIn('new PIXI.Filter(', self.code)
        # negro converge (r - Re²/r), branco diverge (r + Rb²/r), amostra presa na borda
        self.assertIn('s - d * (re * re * negroK / r2) + db * (rb * rb * brancoK / rb2)', self.code)
        self.assertIn('clamp(uv, vec2(0.0), lim - inputSize.zw)', self.code)
        self.assertIn('f.enabled = ativo', self.code)

    def test_lente_antiga_desligada(self):
        t = json.dumps(self.j, ensure_ascii=False)
        self.assertNotIn('"\\"Lente negra\\"", "yes"', t)


if __name__ == '__main__':
    unittest.main()
