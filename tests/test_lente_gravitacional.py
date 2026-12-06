"""Lente gravitacional dos buracos do Juízo: shader nas camadas Fundo e Estrelas, a antiga BulgePinch desligada
(tools/t262_lente_gravitacional.py, tools/t263_disco_de_acrecao.py)."""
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
        # t314 (inverte o visual): o negro aproxima a imagem do centro (s + ...), o branco a afasta (s - ...); amostra presa na borda
        self.assertIn('s + d * (re * re * negroK / r2) - db * (rb * rb * brancoK / rb2)', self.code)
        self.assertIn('clamp(uv, vec2(0.0), lim - inputSize.zw)', self.code)
        self.assertIn('f.enabled = juizo || fundo', self.code)

    def test_lente_antiga_desligada(self):
        t = json.dumps(self.j, ensure_ascii=False)
        self.assertNotIn('"\\"Lente negra\\"", "yes"', t)


    def test_disco_e_jatos(self):
        """t263: disco de acreção no negro e raios no branco, só na camada Estrelas (fundo < 0.5)."""
        for n in ('juizo_disco_forca', 'juizo_disco_inc', 'juizo_disco_dentro', 'juizo_disco_fora', 'juizo_disco_giro',
                  'juizo_disco_doppler', 'juizo_disco_halo', 'juizo_disco_quente', 'juizo_disco_frio', 'juizo_jato_forca',
                  'juizo_jato_vel', 'juizo_jato_raios', 'juizo_jato_alcance', 'juizo_jato_cor'):
            self.assertIn(n, self.v, n)
            self.assertIn(f'"{n}"', self.code, n)
        self.assertIn('if (fundo < 0.5)', self.code)
        self.assertIn('getTimeFromStart()', self.code)

    def test_disco_preto_nao_cobre_o_disco(self):
        t = json.dumps(self.j, ensure_ascii=False)
        self.assertIn('"PrimitiveDrawing::FillOpacity"}, "parameters": ["juizo_negro", "=", "0"]', t)

    def test_negro_nao_acende_ao_ser_revelado(self):
        """t264: o contorno do disco desenhado do negro não aparece (acendia quando o feixe passava)."""
        t = json.dumps(self.j, ensure_ascii=False)
        self.assertIn('"PrimitiveDrawing::OutlineOpacity"}, "parameters": ["juizo_negro", "=", "0"]', t)

if __name__ == '__main__':
    unittest.main()
