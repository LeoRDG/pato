"""Estrelas: pontos redondos com brilho curto (t281; antes quadrados de pixel), numa camada
só delas (Estrelas, acima do Fundo) com bloom e a lente do buraco negro (tools/arte_estrelas_redondas.py,
tools/t167_estrelas_brilham.py)."""
import json, os, sys, unittest
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class EstrelasBrilham(unittest.TestCase):
    def test_imagens_redondas(self):
        """desde tools/arte_estrelas_redondas.py: ponto redondo branco com brilho curto (nada de quadrado de pixel)."""
        for n, lado in (('estrela_p', 72), ('estrela_g', 120)):
            a = np.array(Image.open(os.path.join(RAIZ, f'assets/paraiso/deus/{n}.png')).convert('RGBA'))
            self.assertEqual(a.shape[:2], (lado, lado), n)
            self.assertTrue((a[:, :, :3] == 255).all(), n + ': branco (a cor vem do jogo)')
            self.assertEqual(a[0, 0, 3], 0, n + ': cantos transparentes, não é um quadrado cheio')
            self.assertEqual(a[lado // 2, lado // 2, 3], 255, n + ': miolo cheio')
            self.assertTrue((a[:, :, 3] < 255).any() and (a[:, :, 3] > 0).sum() > (a[:, :, 3] == 255).sum(), n + ': brilho em volta')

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
