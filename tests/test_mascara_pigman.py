"""Máscara do pigman sem pontos repetidos (tools/t276_mascara_pigman_sem_pontos_repetidos.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import t276_mascara_pigman_sem_pontos_repetidos as t


class MascaraPigman(unittest.TestCase):
    def test_retangulo_de_80_sem_arestas_vazias(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        for s in t.quadros(d):
            (m,) = s['customCollisionMask']
            self.assertFalse(t.repetido(m), s['image'])
            self.assertEqual(len(m), 4, s['image'])
            xs = sorted({p['x'] for p in m}); ys = sorted({p['y'] for p in m})
            self.assertEqual((xs[1] - xs[0], ys[1] - ys[0]), (80, 80), s['image'])


if __name__ == '__main__':
    unittest.main()
