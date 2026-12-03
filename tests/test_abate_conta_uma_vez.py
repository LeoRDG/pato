"""Cada inimigo da fase pontua uma vez só por corrida (tools/t266_abate_conta_uma_vez.py)."""
import json, os, sys, unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, 'tools'))
import gd_mig as m
import t266_abate_conta_uma_vez as t


class AbateContaUmaVez(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = json.load(open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8'))

    def test_corrida_tem_abatidos(self):
        corrida = next(v for v in self.d['variables'] if v['name'] == 'corrida')
        (a,) = [c for c in corrida['children'] if c['name'] == 'abatidos']
        self.assertEqual(a['type'], 'structure')

    def test_id_no_comeco_da_cena(self):
        g, _, _ = t.pontua(self.d)
        e = g['events'][0]
        self.assertEqual([c['type']['value'] for c in e['conditions']], ['DepartScene'])
        self.assertEqual(e['events'][0]['parameterObjects'], 'Inimigo')
        self.assertIn('abate_id', ''.join(e['events'][0]['inlineCode']))

    def test_checa_antes_de_pontuar(self):
        _, morre, conta = t.pontua(self.d)
        i = morre['events'].index(conta)
        antes = morre['events'][i - 1]
        self.assertEqual(antes['type'], 'BuiltinCommonInstructions::JsCode')
        self.assertIn('"abatidos"', ''.join(antes['inlineCode']))
        # a pontuação continua pulando as invocadas
        self.assertIn(['Inimigo', 'invocada', 'False', ''], [c['parameters'] for c in conta['conditions']])

    def test_corrida_nova_zera(self):
        e = t.nova(self.d)
        self.assertIn('clearChildren', ''.join(e['events'][0]['inlineCode']))
        self.assertEqual(e['events'][0]['inlineCode'][0], 'try {')

    def test_lista_de_quem_volta(self):
        v = next(v for v in self.d['variables'] if v['name'] == 'abate_voltam')
        self.assertEqual(v['type'], 'string')
        for chefe in ('demonio_chefe', 'cutulu', 'deus'):
            self.assertIn(chefe, v['value'].split(';'))

    def test_logica_do_js(self):
        """roda os scripts com objetos falsos: o que já foi abatido não volta e não pontua de novo."""
        import subprocess, shutil
        if not shutil.which('node'):
            self.skipTest('sem node')
        id_js = '\n'.join(t.ID_NO_COMECO['inlineCode'])
        conta_js = '\n'.join(t.CONTA_UMA_VEZ['inlineCode'])
        zera_js = '\n'.join(t.ZERA['inlineCode'])
        prog = r'''
class Var { constructor(){ this.v = null; this.c = {}; }
  setString(s){ this.v = s; } getAsString(){ return this.v == null ? "" : String(this.v); }
  setBoolean(b){ this.v = b; } getAsBoolean(){ return !!this.v; }
  hasChild(k){ return k in this.c; } getChild(k){ return this.c[k] || (this.c[k] = new Var()); }
  clearChildren(){ this.c = {}; }
  toJS(){ const o = { v: this.v, c: {} }; for (const k in this.c) o.c[k] = this.c[k].toJS(); return o; }
  static de(o){ const x = new Var(); x.v = o.v; for (const k in o.c) x.c[k] = Var.de(o.c[k]); return x; } }
class Vars { constructor(){ this.m = {}; } has(k){ return k in this.m; } get(k){ return this.m[k] || (this.m[k] = new Var()); } }
const G = new Vars();
G.get("abate_voltam").setString("cutulu; deus");
let vivos;
const runtimeScene = { getGame: () => ({ getVariables: () => G }), getName: () => "Inferno" };
const novo = (nome, x, y, uuid) => { const vs = new Vars(); const o = { getName: () => nome, getX: () => x, getY: () => y,
  persistentUuid: uuid, getVariables: () => vs, deleteFromScene: (c) => { if (c !== runtimeScene) throw 1; vivos.delete(o); } }; return o; };
const cena = () => { const l = [novo("voador", 100.4, 50, null), novo("voador", 300, 50, null), novo("sapo", 0, 0, "u1"),
  novo("cutulu", 9, 9, "c1")]; vivos = new Set(l); return l; };
const comeco = (objects) => { ''' + id_js + r''' };
const conta = (objects) => { ''' + conta_js + r''' };
const zera = () => { ''' + zera_js + r''' };
const pontos = (objects) => objects.filter((o) => !o.getVariables().get("invocada").getAsBoolean()).length;
const nomes = () => [...vivos].map((o) => o.getName() + o.getX()).join(" ");
const C = G.get("corrida");
// corrida nova no Inferno
C.getChild("ativa").setBoolean(true); C.getChild("nivel").setString("Inferno"); zera();
let a = cena(); comeco(a);
const r0 = nomes();
conta([a[0]]); conta([a[2]]); conta([a[3]]);
const r1 = pontos([a[0], a[2], a[3]]);
// foi ao hub: a corrida fica pausada em corridas.Inferno e a corrida global é do hub (inativa)
G.get("corridas").getChild("Inferno").c = Var.de(C.toJS()).c;
C.getChild("ativa").setBoolean(false); C.getChild("nivel").setString("Hub");
let b = cena(); comeco(b);
const r2 = nomes();                                   // voador@100 e sapo somem; cutulu volta
conta([b[3]]);
const r3 = pontos([b[3]]);                            // o chefe que voltou não pontua de novo
// morreu na fase: a corrida da fase já está em corrida
C.c = Var.de(G.get("corridas").getChild("Inferno").toJS()).c;
let c = cena(); comeco(c);
const r4 = nomes();
// corrida nova: tudo volta
zera(); let e = cena(); comeco(e);
const r5 = nomes();
// fase concluída (corrida inativa): tudo volta
C.getChild("ativa").setBoolean(false); G.get("corridas").getChild("Inferno").getChild("ativa").setBoolean(false);
let f = cena(); comeco(f);
console.log(JSON.stringify([r0, r1, r2, r3, r4, r5, nomes()]));
'''
        out = subprocess.run(['node', '-e', prog], capture_output=True, text=True, check=True).stdout
        todos = 'voador100.4 voador300 sapo0 cutulu9'
        self.assertEqual(json.loads(out), [todos, 3, 'voador300 cutulu9', 0, 'voador300 cutulu9', todos, todos])

if __name__ == '__main__':
    unittest.main()
