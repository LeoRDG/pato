"""Tarefa 320: Deus. (1) Os tiros que saem da investida ficam mais rápidos (investida_tiro_vel 380 -> 620) e quicam nas
bordas da tela (Terreno invisível da luta) investida_tiro_ricochetes vezes (4), em vez de sumir na primeira parede; a
velocidade é mantida e o tiro gira para a nova direção. (2) Vida do Deus +33% (vida e max_vida x 1,33, arredondado).
Rodar uma vez:  python3 tools/t320_deus_tiros_da_investida_quicam.py
"""
from gd_mig import *

CODIGO = r'''// t320: tiros de luz do Deus com ricochetes > 0 quicam no Terreno (bordas da tela) em vez de sumir
const ps = runtimeScene.getObjects("projetil_inimigo");
const terr = runtimeScene.getObjects("Terreno");
const bate = (p) => terr.some((t) => gdjs.RuntimeObject.collisionTest(p, t, false));
for (const p of ps) {
  const v = p.getVariables();
  const n = v.get("ricochetes").getAsNumber();
  if (n <= 0) continue;
  if (p.__px === undefined) { p.__px = p.getX(); p.__py = p.getY(); }
  if (bate(p)) {
    const cx = p.getX(), cy = p.getY();
    p.setPosition(p.__px, cy);
    const ry = bate(p);
    p.setPosition(cx, p.__py);
    const rx = bate(p);
    const ambos = !rx && !ry;
    p.setPosition(p.__px, p.__py);
    const f = p.getAverageForce();
    const fx = f.getX() * (rx || ambos ? -1 : 1), fy = f.getY() * (ry || ambos ? -1 : 1);
    p.clearForces();
    p.addForce(fx, fy, 1);
    p.setAngle(Math.atan2(fy, fx) * 180 / Math.PI);
    v.get("ricochetes").setNumber(n - 1);
  }
  p.__px = p.getX(); p.__py = p.getY();
}'''


def migra(d):
    ids = Ids('t320')
    deus = objeto(d, 'deus')['variables']
    poe_vars(ids, deus, 'deus', [('investida_tiro_ricochetes', 4)])
    for v in deus:
        if v['name'] == 'investida_tiro_vel':
            v['value'] = 620
        if v['name'] in ('vida', 'max_vida'):
            v['value'] = round(v['value'] * 1.33)
    poe_vars(ids, objeto(d, 'projetil_inimigo')['variables'], 'projetil_inimigo', [('ricochetes', 0)])
    # os dois tiros da investida levam os ricochetes
    n = 0
    for e in todos(folha(d, 'InimigosParaiso')['events']):
        acts = e.get('actions', [])
        if any(a['parameters'][-1:] == ['deus.investida_tiro_ttl'] for a in acts):
            acts.append(setn('projetil_inimigo', 'ricochetes', '=', 'deus.investida_tiro_ricochetes'))
            n += 1
    assert n == 2, n
    # a parede só apaga o projétil que não quica mais
    paredes = [e for e in todos(folha(d, 'Combate')['events'])
               if any(c['type']['value'] == 'CollisionNP' and c['parameters'][:2] == ['projetil_inimigo', 'Terreno'] for c in e.get('conditions', []))
               and any(a['type']['value'] == 'Delete' for a in e.get('actions', []))]
    assert len(paredes) == 1, len(paredes)
    paredes[0]['conditions'].insert(0, num('projetil_inimigo', 'ricochetes', '<=', '0'))
    folha(d, 'InimigosParaiso')['events'].append({'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': CODIGO.split('\n'),
                                                  'parameterObjects': '', 'useStrict': True, 'eventsSheetExpanded': False, 'actions': []})


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'investida_tiro_ricochetes' for v in objeto(d, 'deus')['variables']), 't320')
