"""Teste: multiplicadores de dificuldade por fase (tools/t230_dificuldade_por_fase.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class DificuldadePorFase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def cena(self, nome):
        L = next(l for l in self.d['layouts'] if l['name'] == nome)
        return {v['name']: v.get('value') for v in L['variables']}

    def test_toda_cena_tem_os_multiplicadores(self):
        for L in self.d['layouts']:
            v = self.cena(L['name'])
            self.assertIn('fase_vida_inimigos', v, L['name'])
            self.assertIn('fase_dano_inimigos', v, L['name'])

    def test_fases_de_depois_mais_fortes(self):
        inf, pur, par = (self.cena(n) for n in ('Inferno', 'Purgatorio', 'Paraiso'))
        for k in ('fase_vida_inimigos', 'fase_dano_inimigos'):
            self.assertLess(inf[k], pur[k])
            self.assertLess(pur[k], par[k])

    def test_eventos_usam_os_multiplicadores(self):
        ini = json.dumps(m.folha(self.d, 'Inimigos'), ensure_ascii=False)
        self.assertIn('GlobalVariable(vida_inimigos_mult) * fase_vida_inimigos', ini)
        jog = json.dumps(m.folha(self.d, 'Jogador'), ensure_ascii=False)
        self.assertEqual(jog.count('* dificuldade_dano * fase_dano_inimigos))'), 2)
        self.assertNotIn('* dificuldade_dano))', jog)


if __name__ == '__main__':
    unittest.main()
