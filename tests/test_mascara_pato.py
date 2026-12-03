"""Máscara do pato menor que o desenho (tools/t274_mascara_pato.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import t274_mascara_pato as t


class MascaraPato(unittest.TestCase):
    def test_mesmo_retangulo_em_todos_os_quadros(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        for s in t.quadros(d):
            (m,) = s['customCollisionMask']
            xs = sorted({p['x'] for p in m}); ys = sorted({p['y'] for p in m})
            self.assertEqual((xs, ys), ([8, 28], [14, 31]), s['image'])
            self.assertEqual(8 + 28, 36, 'centrada na imagem de 36 px (o GDevelop espelha a máscara)')


if __name__ == '__main__':
    unittest.main()
