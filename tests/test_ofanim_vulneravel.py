"""O ofanim leva dano aberto ou fechado e voa mais alto (tools/t223_ofanim_sem_invulneravel.py)."""
import json, os, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOGO = os.environ.get('JOGO_JSON', os.path.join(RAIZ, 'jogo.json'))


def todos(evs):
    for e in evs:
        yield e
        yield from todos(e.get('events') or [])


class OfanimVulneravel(unittest.TestCase):
    def test_sem_invulneravel_nem_reflexo(self):
        d = json.load(open(JOGO, encoding='utf-8'))
        ev = next(x for x in d['externalEvents'] if x['name'] == 'InimigosParaiso')['events']
        for e in todos(ev):
            for a in e.get('actions') or []:
                if a['type']['value'] == 'SetBooleanObjectVariable' and a['parameters'][0] == 'ofanim':
                    self.assertNotIn(a['parameters'][1], ('invulneravel', 'reflete'))
        v = {x['name']: x['value'] for x in next(o for o in d['objects'] if o['name'] == 'ofanim')['variables']}
        self.assertIs(v['invulneravel'], False)
        self.assertIs(v['reflete'], False)
        self.assertGreater(v['altura'], 200)


if __name__ == '__main__':
    unittest.main()
