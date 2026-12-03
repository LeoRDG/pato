"""Contador de fps no canto de baixo à esquerda (tools/t268_contador_fps.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import t268_contador_fps as t


class ContadorFps(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def test_variaveis(self):
        K = next(v for v in self.d['variables'] if v['name'] == 'fps_contador')
        self.assertEqual({c['name'] for c in K['children']}, {k for k, _ in t.VARS})

    def test_script_no_bloco_desempenho(self):
        js = [e for e in t.bloco(self.d)['events'] if e['type'].endswith('JsCode')]
        codigo = '\n'.join(js[-1]['inlineCode'])
        self.assertIn(t.MARCA, codigo)
        self.assertEqual(js[-1]['inlineCode'][0], 'try {')
        self.assertIn('left:0;bottom:0;pointer-events:none', codigo)
        for k, _ in t.VARS:
            self.assertIn(f'"{k}"', codigo)


if __name__ == '__main__':
    unittest.main()
