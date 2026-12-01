"""Os riscos de vento da subida somem no espaço (tools/t265_vento_some_no_espaco.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class VentoSomeNoEspaco(unittest.TestCase):
    def test_fluxo_cai_com_o_espaco(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        self.assertIn('vento_fluxo', m.vars_cena(d, 'Paraiso'))
        t = json.dumps(m.acha(m.cena(d, 'Paraiso')['events'], 'Vento da subida'), ensure_ascii=False)
        self.assertIn('"ParticleSystem::SetFlow"}, "parameters": ["vento_subida", "=", '
                      '"vento_fluxo * (1 - bg_espaco.Opacity() / bg_espaco.opacidade_max)"]', t)


if __name__ == '__main__':
    unittest.main()
