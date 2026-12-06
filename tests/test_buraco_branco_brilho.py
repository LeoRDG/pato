"""Buraco branco com miolo liso e brilho largo, surgindo no lugar com um estouro e acendendo a cena
(tools/t257_buraco_branco_brilho.py, tools/t258_buraco_branco_luz.py)."""
import json, os, sys, unittest
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m


def tx(e):
    return json.dumps(e, ensure_ascii=False)


class BuracoBrancoBrilho(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))
        cls.deus = m.acha(m.folha(cls.d, 'InimigosParaiso')['events'], 'Deus')['events']
        cls.j = m.acha(cls.deus, 'Juízo: o feixe')
        cls.v = {x['name']: x['value'] for x in m.objeto(cls.d, 'deus')['variables']}

    def test_arte(self):
        a = np.array(Image.open(os.path.join(RAIZ, 'assets/paraiso/deus/buraco_branco.png')).convert('RGBA'))[:, :, 3].astype(int)
        c, r = a.shape[0] // 2, self.v['juizo_branco_luz_miolo']
        self.assertEqual(a[c, c], 255)
        self.assertEqual(a[c, c + r - 3], 255, 'miolo liso')
        self.assertTrue(20 < a[c, c + int(r * 1.4)] < 200, 'brilho em volta')
        self.assertEqual(a[c, 1], 0, 'some na borda')
        self.assertGreater(len(np.unique(a)), 50, 'degradê liso')

    def test_objeto_e_ciclo(self):
        self.assertIsNotNone(m.objeto(self.d, 'juizo_branco_luz'))
        t = tx(self.deus)
        self.assertEqual(t.count('"Delete"}, "parameters": ["juizo_branco_luz"'),
                         t.count('"Delete"}, "parameters": ["juizo_buracos"'))
        self.assertIn('"Create"}, "parameters": ["", "juizo_branco_luz"', tx(self.j))

    def test_puxado_sem_estouro(self):
        """o estouro da t257 saiu na t259: o branco é puxado como o negro e cresce no caminho."""
        t = tx(self.j)
        self.assertNotIn('sin(ToRad(180 * deus.juizo_branco_u))', t)
        self.assertIn('"juizo_branco_s", "=", "deus.juizo_buraco_tam_ini + (1 - deus.juizo_buraco_tam_ini) * deus.juizo_branco_e"', t)
        self.assertIn('deus.juizo_buraco_raio * deus.juizo_branco_s', t)
        self.assertIn('CameraCenterX(\\"\\", 0) + deus.juizo_branco_ox - juizo_branco_luz.Width() / 2', t)
        self.assertNotIn('deus.juizo_branco_dx - juizo_branco_luz', t)

    def test_so_teleporta_depois_de_chegar(self):
        # t305: o pato começa a ser engolido no negro (que precisa ter chegado) e sai no branco ao fim da animação
        (tele,) = [e for e in m.todos(self.j['events']) if 'juizo_buraco_raio' in tx(e.get('conditions', [])) and '"pato"' in tx(e.get('conditions', []))]
        self.assertIn('"deus", "juizo_negro_t", ">=", "1"', tx(tele['conditions']))
        self.assertIn('deus.juizo_negro_dx', tx(tele['conditions']))
        self.assertIn('dentro', tx(tele['actions']))
        (fim,) = [e for e in m.todos(self.j['events']) if 'deus.juizo_branco_ox - pato.Width() / 2' in tx(e.get('actions', [])) and 'eng_t' in tx(e.get('conditions', []))]
        self.assertIn('fora', tx(fim['actions']))

    def test_luz_acende_o_branco(self):
        """a camada Luz deixava o branco lilás; uma luz no centro do buraco o acende (t258)."""
        self.assertEqual(m.objeto(self.d, 'luz_buraco_branco')['type'], 'Lighting::LightObject')
        t = tx(self.j)
        self.assertIn('"Create"}, "parameters": ["", "luz_buraco_branco", "CameraCenterX(\\"\\", 0) + deus.juizo_branco_dx"', t)
        self.assertIn('deus.juizo_buraco_raio * deus.juizo_branco_s * deus.juizo_branco_luz_raio_k', t)
        d = tx(self.deus)
        self.assertEqual(d.count('"Delete"}, "parameters": ["luz_buraco_branco"'),
                         d.count('"Delete"}, "parameters": ["juizo_branco_luz"'))

    def test_branco_nao_pulsa_com_o_clarao(self):
        """t261: o clarão do horizonte (juizo_flare) fica só no negro; o branco não muda de tamanho nem ganha anel."""
        (e,) = [e for e in m.todos(self.j['events']) if '"SetXY"}, "parameters": ["juizo_branco_luz"' in tx(e.get('actions', []))]
        self.assertNotIn('juizo_flare', tx(e['actions']))

if __name__ == '__main__':
    unittest.main()
