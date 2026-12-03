"""Um hub por reino (tools/t122_hubs_por_reino.py)."""
import json, os, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = os.environ.get('JOGO_JSON', os.path.join(RAIZ, 'jogo.json'))


def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get('events') or [])


class Hubs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(JOGO, encoding='utf-8'))
        cls.cenas = {l['name']: l for l in cls.d['layouts']}
        cls.ext = {x['name']: x for x in cls.d['externalEvents']}

    def var(self, cena, nome):
        return next(v['value'] for v in self.cenas[cena]['variables'] if v['name'] == nome)

    def test_cada_cena_sabe_o_seu_hub(self):
        esperado = {'Hub': 'Hub', 'Inferno': 'Hub', 'Teste': 'Hub', 'Purgatorio': 'HubPurgatorio',
                    'HubPurgatorio': 'HubPurgatorio', 'Paraiso': 'HubParaiso', 'HubParaiso': 'HubParaiso'}
        for cena, hub in esperado.items():
            self.assertEqual(self.var(cena, 'hub'), hub, cena)
        # toda cena que liga Jogador ou Portais tem a variável
        for nome, l in self.cenas.items():
            if any(e.get('target') in ('Jogador', 'Portais') for e in l['events']):
                self.assertIn('hub', [v['name'] for v in l['variables']], nome)

    def test_saida_do_paraiso_vai_para_o_hub(self):
        # t232: o Paraíso sai por portais, que trocam "Hub" pelo hub do reino (Portais > Hub do reino)
        ps = [i for i in self.cenas['Paraiso']['instances'] if i['name'] == 'portal']
        self.assertEqual(len(ps), 2)
        self.assertEqual(self.var('Paraiso', 'hub'), 'HubParaiso')

if __name__ == '__main__':
    unittest.main()
