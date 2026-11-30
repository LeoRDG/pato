"""Tarefa 249: o pato não atravessa mais as plataformas que se mexem.
As plataformas móveis (Inferno), radiais e as que somem (Purgatório) são jumpthru, e o comportamento de plataforma
ignora uma jumpthru que já esteja sobreposta ao pato no começo do quadro. Como elas são movidas pelos eventos (depois
do passo da física), uma plataforma que sobe ou anda de lado para dentro do pato que cai o pegava alguns pixels por
dentro, e ele atravessava.
Evento "Pouso nas plataformas" no fim das folhas CenarioInferno e CenarioPurgatorio: depois que elas se mexem, se uma
entrou no pato que está caindo (no máximo o que ela andou no quadro + plataforma_pouso.folga) e o pato estava em cima
dela, ele é posto em cima; no quadro seguinte a física o faz pousar. Não age com o pato subindo (pular por baixo
continua atravessando) nem logo depois de descer da plataforma com baixo (plataforma_pouso.soltar_tempo).
Rodar uma vez:  python3 tools/t249_pouso_plataformas.py
"""
from gd_mig import *

ids = Ids('t249')
GRUPO = 'Pouso nas plataformas'
VARS = [('folga', 6), ('soltar_tempo', 0.35)]

JS = r'''// Pouso nas plataformas (t249): as plataformas jumpthru se mexem nos eventos, depois da física. Se uma entrou
// alguns pixels no pato que cai, a física a ignoraria no próximo quadro e ele atravessaria: põe o pato em cima dela.
const C = runtimeScene.getGame().getVariables().get("plataforma_pouso");
const folga = C.getChild("folga").getAsNumber();
const soltar = C.getChild("soltar_tempo").getAsNumber();
const agora = runtimeScene.getTimeManager().getTimeFromStart() / 1000;
const plats = [];
for (const nome of ["plataforma_movel", "plataforma_radial", "plataforma_some"])
  for (const o of runtimeScene.getObjects(nome) || []) plats.push(o);
for (const p of runtimeScene.getObjects("pato") || []) {
  const b = p.getBehavior("PlatformerObject");
  if (!b) continue;
  if (b.isUsingControl("Down") || b.isUsingControl("Release")) p.__soltou = agora;
  const subindo = b.isJumping() && !b.isFalling();
  if (b.isOnFloor() || subindo || b.isGrabbingPlatform() || b.isOnLadder()) continue;
  if (p.__soltou !== undefined && agora - p.__soltou < soltar) continue;
  const pa = p.getAABB();
  for (const o of plats) {
    if (o.__py === undefined) continue;
    const pb = o.getBehavior("Platform");
    if (pb && !pb.activated()) continue;
    const oa = o.getAABB();
    if (pa.max[0] <= oa.min[0] || pa.min[0] >= oa.max[0]) continue;
    const dy = o.getY() - o.__py;
    const fundo = p.getAABB().max[1];
    const dentro = fundo - oa.min[1];
    if (dentro > 0 && dentro <= Math.max(0, -dy) + Math.abs(o.getX() - o.__px) + folga && fundo <= oa.min[1] - dy + folga) {
      p.setY(p.getY() - dentro);
      break;
    }
  }
}
for (const o of plats) { o.__px = o.getX(); o.__py = o.getY(); }'''


def migra(d):
    lista = d['variables']
    t = next((v for v in lista if v['name'] == 'plataforma_pouso'), None)
    if t is None:
        t = {'name': 'plataforma_pouso', 'persistentUuid': ids('var/plataforma_pouso'), 'type': 'structure', 'children': []}
        lista.append(t)
    poe_vars(ids, t['children'], 'plataforma_pouso', VARS)
    for f in ('CenarioInferno', 'CenarioPurgatorio'):
        js = {'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': JS.split('\n'), 'parameterObjects': '',
              'useStrict': True, 'eventsSheetExpanded': False}
        folha(d, f)['events'].append(grupo(GRUPO, [js]))


if __name__ == '__main__':
    roda(migra, lambda d: any(e.get('name') == GRUPO for e in folha(d, 'CenarioInferno')['events']), 't249')
