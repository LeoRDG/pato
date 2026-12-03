"""Correntes de luz feitas com efeitos e partículas do GDevelop: a textura é só uma cor lisa, a forma vem do
desfoque (KawaseBlur) e do brilho (Glow), e o corpo da luz é um fluxo de partículas grandes e suaves subindo
(corrente_nevoa), além das faíscas (tools/t183_correntes_efeitos.py)."""
import json, os, sys, unittest
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


def tx(e):
    return json.dumps(e, ensure_ascii=False)


class CorrentesEfeitos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def test_textura_lisa(self):
        a = np.array(Image.open(os.path.join(RAIZ, 'assets/paraiso/corrente_luz.png')).convert('RGBA'))
        self.assertEqual(len(np.unique(a.reshape(-1, 4), axis=0)), 1, 'uma cor só: o desenho vem dos efeitos')

    def test_efeitos(self):
        ef = {e['effectType']: e for e in m.objeto(self.d, 'corrente_luz')['effects']}
        self.assertGreater(ef['KawaseBlur']['doubleParameters']['blur'], 0)
        self.assertGreater(ef['Glow']['doubleParameters']['outerStrength'], 0)

if __name__ == '__main__':
    unittest.main()
