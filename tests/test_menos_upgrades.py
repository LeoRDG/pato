"""Teste: loja com 7 upgrades (t227) e níveis abertos por fase terminada (t228)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


def tx(e):
    return json.dumps(e, ensure_ascii=False)


class MenosUpgrades(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.g = {v['name']: v for v in cls.d['variables']}
        cls.cat = [{c['name']: c['value'] for c in i['children']} for i in cls.g['loja_catalogo']['children']]

    def test_catalogo(self):
        self.assertEqual([i['id'] for i in self.cat], ['cadencia', 'dano', 'velocidade', 'vida', 'ricochete', 'perfuracao', 'eletricidade'])
        self.assertEqual({c['name'] for c in self.g['upgrades_removidos']['children']}, {'recarga', 'pulo', 'vampirismo', 'estilhaco', 'laser'})
        total = sum(round(i['preco_base'] * i['preco_mult'] ** n) for i in self.cat for n in range(int(i['nivel_max'])))
        self.assertEqual(total, 7000)

    def test_cadencia_faz_a_recarga(self):
        s = tx(self.d)
        self.assertNotIn('GlobalVariable(upgrades.recarga)', s)
        self.assertIn('Arma.recarga_base * pow(pato.upg_recarga, GlobalVariable(upgrades.cadencia))', s)

    def test_laser_sempre(self):
        self.assertIs(self.g['mira_laser']['value'], True)
        self.assertNotIn('GlobalVariable(upgrades.laser)', tx(m.folha(self.d, 'Jogador')))

    def test_devolve_moedas_do_save(self):
        js = next(e['inlineCode'] for f in self.d['layouts'] for e in m.todos(f['events'])
                  if e.get('type') == 'BuiltinCommonInstructions::JsCode' and any('getItem("pato_save")' in l for l in e['inlineCode']))
        s = '\n'.join(js)
        self.assertIn('V.get("upgrades_removidos")', s)
        self.assertIn('V.get("moedas_total").add(total)', s)
        self.assertIn('"fases_concluidas"]', s)

    def test_niveis_por_fase(self):
        self.assertEqual({c['name']: c['value'] for c in self.g['loja_nivel_fase']['children']}, {'inicio': 1, 'Inferno': 2, 'Purgatorio': 3})
        self.assertEqual({c['name'] for c in self.g['fases_concluidas']['children']}, {'Inferno', 'Purgatorio', 'Paraiso'})
        loja = tx(m.folha(self.d, 'Loja'))
        self.assertIn('"loja_nivel", ">=", "loja_lim"', loja)
        self.assertIn('"loja_sel_trava", "=", "loja_trava"', loja)
        marca = '"fases_concluidas[CurrentSceneName()]", "True"'
        self.assertIn(marca, tx(m.folha(self.d, 'Portais')))
        self.assertIn(marca, tx(next(l for l in self.d['layouts'] if l['name'] == 'Paraiso')))
        hubs = tx(m.folha(self.d, 'Hubs'))
        self.assertIn('TERMINE O', hubs)
        self.assertIn('"loja_sel_bloq", "=", "0"', hubs)

    def test_painel_do_pato(self):
        H = tx(m.folha(self.d, 'Hubs'))
        self.assertNotIn('PULOS NO AR', H)
        self.assertNotIn('"LASER"', H)
        self.assertIn('"ui_card.lpato.linhas", "=", "5"', H)


if __name__ == '__main__':
    unittest.main()
