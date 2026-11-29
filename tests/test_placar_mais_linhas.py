"""Teste: mais gente nos placares (tools/t225_placar_mais_linhas.py)."""
import json, os, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class PlacarMaisLinhas(unittest.TestCase):
    def setUp(self):
        self.t = open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8').read()
        d = json.loads(self.t)
        self.v = {v['name']: {c['name']: c['value'] for c in v['children']} for v in d['variables'] if v['name'] in ('hub_placar', 'fim_tela')}

    def test_numeros_sao_variaveis(self):
        self.assertGreater(self.v['hub_placar']['top_n'], 5)
        self.assertGreater(self.v['fim_tela']['top_n'], 8)
        self.assertIn('"&n=\\" + n(\\"top_n\\")', self.t)

    def test_estado_do_envio_quebra_em_duas_linhas(self):
        self.assertIn('const quebra = estado ? estado[0].indexOf(\\": \\") : -1;', self.t)
        self.assertNotIn('txt(\\"estado\\", estado[0], xe, y,', self.t)


if __name__ == '__main__':
    unittest.main()
