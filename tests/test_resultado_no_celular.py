"""Tela de fim de fase no celular: sai com um toque e fica centrada (tools/t271_resultado_no_celular.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import t271_resultado_no_celular as t


class ResultadoNoCelular(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def test_toque_fecha(self):
        tipos = [s['type']['value'] for s in t.voltar(self.d)['subInstructions']]
        self.assertIn('HasAnyTouchOrMouseStarted', tipos)
        self.assertIn('MouseButtonFromTextReleased', tipos)

    def test_dica_do_toque_traduzida(self):
        self.assertIn('TOQUE PARA CONTINUAR', ''.join(t.tela(self.d)['inlineCode']))
        tr = next(v for v in self.d['variables'] if v['name'] == 'traducao_en')
        pares = [{x['name']: x['value'] for x in c['children']} for c in tr['children']]
        self.assertIn({'pt': 'TOQUE PARA CONTINUAR', 'en': 'TAP TO CONTINUE'}, pares)

    def test_escala_logica_para_todas_as_cenas(self):
        J = t.desempenho_js(self.d)['inlineCode']
        codigo = '\n'.join(J)
        self.assertIn('RuntimeScenePixiRenderer.prototype', codigo)
        self.assertIn('pr.screen.width / g.getGameResolutionWidth()', codigo)
        # antes da troca de resolução do celular, para valer já na primeira cena
        self.assertLess(codigo.index(t.MARCA), codigo.index('r.resolution = res;'))


if __name__ == '__main__':
    unittest.main()
