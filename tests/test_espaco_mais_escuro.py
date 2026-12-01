"""O espaço do chefe final mais preto: a camada Fundo escurece conforme o bg_espaco aparece
(tools/t260_espaco_mais_escuro.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class EspacoMaisEscuro(unittest.TestCase):
    def test_fundo_escurece_no_espaco(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        v = {x['name']: x['value'] for x in m.objeto(d, 'bg_espaco')['variables']}
        self.assertLess(v['escurece'], 1)
        t = json.dumps(m.acha(m.cena(d, 'Paraiso')['events'], 'Céu para o espaço'), ensure_ascii=False)
        self.assertIn('"\\"Fundo\\"", "\\"Menos vibrante\\"", "\\"brightness\\"", '
                      '"1 - (1 - bg_espaco.escurece) * bg_espaco.Opacity() / bg_espaco.opacidade_max"', t)


if __name__ == '__main__':
    unittest.main()
