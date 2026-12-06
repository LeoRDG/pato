"""Juízo: os buracos são puxados de fora da tela até o lugar junto com as estrelas, crescendo (tools/t256_buracos_puxados.py, tools/t259_buracos_entram_com_as_estrelas.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


def tx(e):
    return json.dumps(e, ensure_ascii=False)


class BuracosPuxados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.j = m.acha(m.acha(m.folha(cls.d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
        cls.evs = list(m.todos(cls.j['events']))
        cls.v = {x['name']: x['value'] for x in m.objeto(cls.d, 'deus')['variables']}

    def acha(self, trecho):
        return [e for e in self.evs if trecho in tx(e.get('actions', []))]

    def test_variaveis(self):
        for n in ('juizo_buraco_viagem', 'juizo_buraco_tam_ini', 'juizo_buraco_viagem_vis'):
            self.assertIn(n, self.v)
        self.assertLess(self.v['juizo_buraco_viagem'], self.v['juizo_ir'] + self.v['juizo_sugar'] + self.v['juizo_aviso'],
                        'o negro chega antes do feixe')

    def test_puxa_antes_de_desenhar(self):
        (puxa,) = [e for e in self.j['events'] if '"deus", "juizo_negro_ox"' in tx(e)
                   and '"PrimitiveDrawing::Circle"' not in tx(e)]
        (desenho,) = [e for e in self.j['events'] if '"PrimitiveDrawing::Circle"}, "parameters": ["juizo_negro"' in tx(e)]
        self.assertLess(self.j['events'].index(puxa), self.j['events'].index(desenho))

    def test_entram_de_fora_com_as_estrelas(self):
        """t285: os dois vêm de longe (perto do centro, pequenos) para o lugar deles, acelerando, e só andam depois que a sucção começa."""
        (puxa,) = [e for e in self.j['events'] if '"deus", "juizo_negro_ox"' in tx(e)
                   and '"PrimitiveDrawing::Circle"' not in tx(e)]
        (anda, pos) = puxa['events']
        self.assertIn('"deus", "juizo_branco_ativo", "True"', tx(anda['conditions']))
        self.assertIn('"juizo_negro_t"', tx(anda['actions']))
        self.assertIn('"juizo_branco_t"', tx(anda['actions']))
        for q in ('negro', 'branco'):
            self.assertIn(f'deus.juizo_{q}_dx * (deus.juizo_buraco_origem + (1 - deus.juizo_buraco_origem) * deus.juizo_{q}_e)', tx(pos['actions']))
            self.assertIn(f'pow(deus.juizo_{q}_t, deus.juizo_buraco_curva)', tx(pos['actions']))

    def test_desenho_usa_posicao_puxada(self):
        t = tx(self.evs)
        (negro,) = [e for e in self.evs if '"PrimitiveDrawing::Circle"}, "parameters": ["juizo_negro"' in tx(e.get('actions', []))]
        self.assertNotIn('juizo_negro_dx', tx(negro['actions']), 'círculo e lente seguem a posição puxada')
        self.assertIn('deus.juizo_lente_negra * deus.juizo_negro_e', t)
        self.assertIn('max(deus.juizo_negro_k, (1 - deus.juizo_negro_e) * deus.juizo_buraco_viagem_vis)', t)


if __name__ == '__main__':
    unittest.main()
