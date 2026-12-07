"""Tarefa 317: o pato atravessava as plataformas que se mexem (plataforma_movel no Inferno, plataforma_radial no Purgatório) ao
cair nelas quase parado na vertical, como no fim de um dash (a gravidade do dash é baixa): a plataforma, movida por evento a cada
quadro, subia e engolia os pés dele, e uma plataforma de passar por cima (jumpthru) só segura quem chega por cima dela.
Um JavaScript no fim das folhas CenarioInferno e CenarioPurgatorio (depois de a plataforma andar): se o pato não está no chão nem
subindo num pulo, e os pés ficaram dentro da laje a menos de pato.plataforma_tolerancia (24 px) do topo, ele é apoiado no topo.
Rodar uma vez:  python3 tools/t317_pato_nao_atravessa_plataforma_movel.py
"""
from gd_mig import *

CODIGO = '''// t317: plataformas movidas por evento (jumpthru): se o pato ficou com os pés dentro da laje, apoia no topo
const p = runtimeScene.getObjects("pato")[0];
if (!p || p.getVariables().get("morto").getAsBoolean()) return;
const comp = p.getBehavior("PlatformerObject");
if (!comp || comp.isOnFloor() || comp.isJumping()) return;
const tol = p.getVariables().get("plataforma_tolerancia").getAsNumber();
const a = p.getAABB();
for (const nome of ["plataforma_movel", "plataforma_radial"]) {
  for (const q of runtimeScene.getObjects(nome)) {
    if (q.isHidden()) continue;
    const b = q.getAABB();
    if (a.max[0] > b.min[0] && a.min[0] < b.max[0] && a.max[1] > b.min[1] && a.max[1] < b.min[1] + tol) {
      p.setY(p.getY() - (a.max[1] - b.min[1]));
      return;
    }
  }
}'''


def migra(d):
    poe_vars(Ids('t317'), objeto(d, 'pato')['variables'], 'pato', [('plataforma_tolerancia', 24)])
    for nome in ('CenarioInferno', 'CenarioPurgatorio'):
        folha(d, nome)['events'].append({'type': 'BuiltinCommonInstructions::JsCode', 'inlineCode': CODIGO.split('\n'),
                                         'parameterObjects': '', 'useStrict': True, 'eventsSheetExpanded': False, 'actions': []})


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'plataforma_tolerancia' for v in objeto(d, 'pato')['variables']), 't317')
