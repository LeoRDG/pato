"""Teste: os atalhos de teste F1 (moedas), X (matar o pato) e C (tirar vida de Deus) saíram do jogo (tools/t224_tira_teclas_debug.py)."""
import json, os, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class SemTeclasDebug(unittest.TestCase):
    def test_sem_teclas(self):
        t = open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8').read()
        d = json.loads(t)
        teclas = []

        def anda(evs):
            for e in evs:
                for c in e.get('conditions') or []:
                    if 'Key' in c['type']['value']:
                        teclas.append(c['parameters'][1].strip('"').lower())
                anda(e.get('events') or [])
        for x in d['externalEvents'] + d['layouts']:
            anda(x['events'])
        self.assertTrue(teclas)
        for k in ('f1', 'x', 'c'):
            self.assertNotIn(k, teclas)
        for v in ('f1_moedas', 'teste_c'):
            self.assertNotIn(v, t)


if __name__ == '__main__':
    unittest.main()
