"""O pulso radial do Deus final é cortado pelas pedras (tools/t277_pulso_quebra_nas_pedras.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class PulsoQuebra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.deus = {v['name']: v for v in m.objeto(d, 'deus')['variables']}
        g = m.acha(m.folha(d, 'InimigosParaiso')['events'], 'Anel de ouro: o pulso')
        cls.txt = json.dumps(g, ensure_ascii=False)

    def test_variaveis(self):
        for n in ('pulso_segmentos', 'pulso_sombra_escala'):
            self.assertIn(n, self.deus)

    def test_anel_em_pedacos_e_sem_circulo(self):
        self.assertIn('PrimitiveDrawing::LineV2', self.txt)
        self.assertNotIn('PrimitiveDrawing::Circle', self.txt)

    def test_pedra_marca_e_dano_respeita(self):
        self.assertIn('pulso_bloq[mod(deus.pulso_ini', self.txt)
        self.assertIn('pulso_bloq[mod(floor(ToDeg(atan2(pato.CenterY()', self.txt)


if __name__ == '__main__':
    unittest.main()
