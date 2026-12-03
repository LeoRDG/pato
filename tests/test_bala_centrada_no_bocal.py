"""A bala nasce junto do pato e sai pela boca do cano (tools/t278_bala_centrada_no_bocal.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class BalaCentrada(unittest.TestCase):
    def test_centro_na_boca_antes_de_guardar_a_origem(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        ini = m.acha(m.folha(d, 'Combate')['events'], 'Balas (alcance, queda e perfuração)')['events'][0]
        ps = [a['parameters'] for a in ini['actions']]
        k = ps.index(['projetil', '=', 'bocal_x - mira_lado * cos(mira_a) * max(0, (bocal_x - pato.CenterX()) * mira_lado * cos(mira_a) + (bocal_y - (pato.Y() + pato.Height() * pato.tiro_ombro_frac)) * sin(mira_a)) + mira_lado * cos(mira_a) * projetil.Width() / 2 - projetil.Width() / 2', '=', 'bocal_y - sin(mira_a) * max(0, (bocal_x - pato.CenterX()) * mira_lado * cos(mira_a) + (bocal_y - (pato.Y() + pato.Height() * pato.tiro_ombro_frac)) * sin(mira_a)) + sin(mira_a) * projetil.Width() / 2 - projetil.Height() / 2'])
        ox = next(i for i, p in enumerate(ps) if p[:2] == ['projetil', 'ox'])
        self.assertLess(k, ox)
        self.assertEqual(ps[k + 1], ['projetil', '=', 'Arma.ZOrder() - 1'])


if __name__ == '__main__':
    unittest.main()
