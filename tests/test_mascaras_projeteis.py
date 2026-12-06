"""Projéteis dos inimigos com a máscara na parte sólida (tools/t275_mascaras_projeteis.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m
import t275_mascaras_projeteis as t

ESPERADO = {'osso': (0, 3, 36, 15), 'bile': (6, 3, 27, 24), 'flecha': (1, 1, 48, 13), 'luz': (94, 94, 230, 230),
            'fogo': (0, 3, 57, 36)}


class MascarasProjeteis(unittest.TestCase):
    def test_parte_solida(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        anims = {a['name']: a for a in m.objeto(d, 'projetil_inimigo')['animations']}
        for nome, caixa in ESPERADO.items():
            for s in anims[nome]['directions'][0]['sprites']:
                self.assertTrue(s['hasCustomCollisionMask'], nome)
                (p,) = s['customCollisionMask']
                self.assertEqual((min(q['x'] for q in p), min(q['y'] for q in p), max(q['x'] for q in p), max(q['y'] for q in p)), caixa, nome)
        # sólidas até a borda: continuam com a imagem inteira
        for nome in ('olho', 'bomba', 'espinho'):
            self.assertFalse(anims[nome]['directions'][0]['sprites'][0].get('customCollisionMask'), nome)


if __name__ == '__main__':
    unittest.main()
