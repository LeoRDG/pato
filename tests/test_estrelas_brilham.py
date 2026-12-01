"""Estrelas: quadrado de pixel cheio como as partículas da apresentação (antes: ponto redondo com brilho), numa camada
só delas (Estrelas, acima do Fundo) com bloom e a lente do buraco negro (tools/arte_estrelas_quadradas.py,
tools/t167_estrelas_brilham.py)."""
import json, os, sys, unittest
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class EstrelasBrilham(unittest.TestCase):
    def test_imagens_quadradas_como_na_apresentacao(self):
        """desde tools/arte_estrelas_quadradas.py: quadrado de pixel cheio, borda dura, como as partículas dos slides."""
        for n, lado in (('estrela_p', 4), ('estrela_g', 6)):
            a = np.array(Image.open(os.path.join(RAIZ, f'assets/paraiso/deus/{n}.png')).convert('RGBA'))
            self.assertEqual(a.shape[:2], (lado, lado), n)
            self.assertTrue((a[:, :, 3] == 255).all(), n + ': cheio, sem degradê')
            self.assertTrue((a[:, :, :3] == 255).all(), n + ': branco (a cor vem do jogo)')

    def test_camada_das_estrelas(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        camadas = m.cena(d, 'Paraiso')['layers']
        nomes = [x['name'] for x in camadas]
        self.assertEqual(nomes.index('Estrelas'), nomes.index('Fundo') + 1)
        ef = {e['name']: e['effectType'] for e in camadas[nomes.index('Estrelas')]['effects']}
        self.assertEqual(ef, {'Brilho das estrelas': 'AdvancedBloom', 'Lente negra': 'BulgePinch'})
        self.assertNotIn('Brilho das estrelas', {e['name'] for e in camadas[nomes.index('Fundo')]['effects']},
                         'no fundo o bloom borrava as nuvens')
        deus = json.dumps(m.acha(m.folha(d, 'InimigosParaiso')['events'], 'Deus'), ensure_ascii=False)
        self.assertIn('"Create"}, "parameters": ["", "estrela", "0", "0", "\\"Estrelas\\""', deus)
        self.assertIn('CameraCenterX(\\"Estrelas\\", 0) + estrela.x_', deus)
        self.assertIn('"SetLayerEffectParameter"}, "parameters": ["", "\\"Estrelas\\"", "\\"Lente negra\\"", "\\"strength\\""', deus)


if __name__ == '__main__':
    unittest.main()
