"""Estrelas do chefe final com parallax por profundidade: cada estrela sorteia estrela.prof e anda, cresce e brilha
conforme ela (tools/t254_estrelas_parallax.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


def tx(e):
    return json.dumps(e, ensure_ascii=False)


class EstrelasParallax(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.evs = list(m.todos(m.acha(m.acha(m.folha(cls.d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']))
        cls.v = {x['name']: x['value'] for x in m.objeto(cls.d, 'deus')['variables']}

    def test_variaveis(self):
        self.assertIn('prof', {x['name'] for x in m.objeto(self.d, 'estrela')['variables']})
        for n in ('estrela_prof_longe', 'estrela_prof_perto', 'estrela_prof_curva', 'estrela_escala_longe',
                  'estrela_escala_perto', 'estrela_brilho_longe'):
            self.assertIn(n, self.v, n)
        self.assertLess(self.v['estrela_prof_longe'], self.v['estrela_prof_perto'])
        self.assertLess(self.v['estrela_escala_longe'], self.v['estrela_escala_perto'])

    def test_criacao_sorteia_profundidade(self):
        (cria, poeira) = [e for e in self.evs if '"Create"}, "parameters": ["", "estrela"' in tx(e.get('actions', []))]  # t304: a segunda é a poeira
        a = tx(cria['actions'])
        self.assertIn('"estrela", "prof", "=", "pow(RandomFloat(1), deus.estrela_prof_curva)"', a)
        self.assertIn('deus.estrela_brilho_longe', a)
        self.assertIn('"ScalableCapability::ScalableBehavior::SetValue"}, "parameters": ["estrela", "Scale"', a)
        # a profundidade vem antes do brilho e do tamanho que dependem dela
        self.assertLess(a.index('"prof", "="'), a.index('deus.estrela_escala_longe'))

    def test_velocidade_depende_da_profundidade(self):
        (pos,) = [a for e in self.evs for a in e.get('actions', [])
                  if a['parameters'][:3] == ['estrela', 'y_', '='] and 'luta_y0' in a['parameters'][3]]
        self.assertIn('deus.estrela_parallax * (deus.estrela_prof_longe + (deus.estrela_prof_perto - '
                      'deus.estrela_prof_longe) * estrela.prof)', pos['parameters'][3])


if __name__ == '__main__':
    unittest.main()
