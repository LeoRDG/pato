"""Teste: balanceamento da revisão (tools/t229_balanceamento.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


class Balanceamento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def v(self, obj, nome):
        return next(x['value'] for x in m.objeto(self.d, obj)['variables'] if x['name'] == nome)

    def test_chefe_do_inferno_com_vida_cheia(self):
        inf = next(l for l in self.d['layouts'] if l['name'] == 'Inferno')
        (ch,) = [i for i in inf['instances'] if i['name'] == 'demonio_chefe']
        self.assertNotIn('vida', {x['name'] for x in ch['initialVariables']})

    def test_invocados_nao_pontuam(self):
        conta = next(e for e in m.todos(m.folha(self.d, 'Combate')['events'])
                     if any(a['parameters'][:1] == ['corrida.abates'] for a in e.get('actions', [])))
        self.assertEqual(conta['actions'][0]['parameters'][:3], ['corrida.abates', '+', '1'])
        self.assertIn(['Inimigo', 'invocada', 'False', ''], [c['parameters'] for c in conta['conditions']])
        grupo = next(g for g in self.d['objectsGroups'] if g['name'] == 'Inimigo')
        for o in grupo['objects']:
            self.assertIn('invocada', {x['name'] for x in m.objeto(self.d, o['name'])['variables']}, o['name'])
        self.assertIs(self.v('canalizador', 'invocada'), True)

    def test_placar_igual_ao_servidor(self):
        pl = {c['name']: c['value'] for c in next(v for v in self.d['variables'] if v['name'] == 'placar')['children']}
        regras = open(os.path.join(RAIZ, 'servidor', 'src', 'regras.js'), encoding='utf-8').read()
        for k in ('pts_conclusao', 'pts_segundo', 'pts_dano', 'pts_morte', 'pts_ida_hub'):
            self.assertIn(f'  {k}: {pl[k]},', regras, k)

    def test_diabinho_rouba_da_carteira_e_devolve_o_valor(self):
        s = json.dumps(m.folha(self.d, 'InimigosInferno'), ensure_ascii=False)
        self.assertIn('min(moedas_total, diabinho.roubo_moedas)', s)
        self.assertIn('"moedas_total", "-", "diabinho.roubadas"', s)
        self.assertIn('"moeda", "valor", "=", "diabinho.roubadas"', s)
        self.assertNotIn('"diabinho", "qtd_moedas", "+"', s)
        self.assertGreater(self.v('diabinho', 'roubo_moedas'), 0)


if __name__ == '__main__':
    unittest.main()
