"""Teste: no celular, com o buffer em desempenho.resolucao_celular, a escala da cena fica em 1 mesmo depois que a
resolução do jogo muda (tools/t226_escala_resolucao_celular.py)."""
import json, os, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class EscalaResolucaoCelular(unittest.TestCase):
    def test_escala_fica_em_1(self):
        d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        achou = []

        def anda(evs):
            for e in evs:
                if e.get('type') == 'BuiltinCommonInstructions::JsCode' and any('resolucao_celular' in l for l in e['inlineCode']):
                    achou.append(e['inlineCode'])
                anda(e.get('events') or [])
        for f in d['externalEvents']:
            anda(f['events'])
        (c,) = achou
        i = c.index('if (cel) {')
        j = c.index('  const cena = runtimeScene.getRenderer().getPIXIContainer();')
        k = c.index('  if (r && res > 0 && (cena.scale.x !== 1 || cena.scale.y !== 1)) cena.scale.set(1, 1);')
        self.assertTrue(i < j < k, 'a correção fica dentro do bloco do celular, depois de mudar a resolução')
        self.assertLess(k, next(n for n, l in enumerate(c) if '_minFPS' in l))   # o limite de quadros saiu daqui (t272)


if __name__ == '__main__':
    unittest.main()
