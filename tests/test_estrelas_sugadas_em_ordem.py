"""Juízo suga as estrelas das mais perto para as mais longe, mais devagar (tools/t255_estrelas_sugadas_em_ordem.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class EstrelasSugadasEmOrdem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        deus = m.acha(m.folha(cls.d, 'InimigosParaiso')['events'], 'Deus')['events']
        cls.acoes = [a for e in m.todos(deus) for a in e.get('actions', [])
                     if a['type']['value'] == 'SetNumberObjectVariable' and a['parameters'][0] == 'estrela']
        cls.v = {x['name']: x['value'] for x in m.objeto(cls.d, 'deus')['variables']}

    def test_variaveis(self):
        for n in ('estrela_suga_ordem', 'estrela_suga_acel_k', 'estrela_suga_acel_longe'):
            self.assertIn(n, self.v, n)

    def test_perto_sai_primeiro(self):
        (a,) = [a for a in self.acoes if a['parameters'][1] == 'atraso']
        self.assertIn('(1 - estrela.prof) * deus.estrela_suga_ordem', a['parameters'][3])
        self.assertIn('deus.juizo_sugar_espalha', a['parameters'][3])

    def test_perto_acelera_mais(self):
        (a,) = [a for a in self.acoes if a['parameters'][1:3] == ['v', '+']]
        self.assertIn('deus.estrela_suga_acel_k', a['parameters'][3])
        self.assertIn('(1 - deus.estrela_suga_acel_longe) * estrela.prof', a['parameters'][3])

    def test_estrela_mais_longe_chega_antes_do_feixe(self):
        v = self.v
        acel = v['juizo_sugar_acel'] * v['estrela_suga_acel_k'] * v['estrela_suga_acel_longe']
        pior = v['juizo_sugar_espalha'] + (2 * 1500 / acel) ** 0.5  # saída mais tarde + 1500 px do canto
        self.assertLess(pior, v['juizo_sugar'] + v['juizo_aviso'])


if __name__ == '__main__':
    unittest.main()
