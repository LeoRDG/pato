"""Tarefa 298: estrelas que descem de cima para o buraco negro (a entrada era só pelos jatos do branco, vindos do lado).
Uma estrela que sai do buraco (estado "dentro") reaparece por cima da tela, perto da vertical do negro, em vez de pelo branco, se
sin(fase) > buraco_chuva_lim (metade delas, fixa por estrela, 0 = metade): nasce em x = buraco_negro_x +- buraco_chuva_larg,
logo acima da tela, descendo a buraco_chuva_vel e já em queda (grav), então cai no negro com a gravidade. buraco_solta 1.6 -> 3.2
(só se ainda for 1.6) para a chuva não ser solta logo ao nascer.
Rodar uma vez:  python3 tools/t298_buracos_de_fundo_chuva.py
"""
from gd_mig import *

NX = 'deus.buraco_negro_x'


def migra(d):
    ids = Ids('t298')
    deus = objeto(d, 'deus')
    poe_vars(ids, deus['variables'], 'deus', [('buraco_chuva_lim', 0), ('buraco_chuva_larg', 220), ('buraco_chuva_vel', 150), ('buraco_chuva_borda', 0.5)])
    for v in deus['variables']:
        if v['name'] == 'buraco_solta' and v['value'] == 1.6:
            v['value'] = 3.2
    est = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Estrelas')['events']
    (den,) = [e for e in est if any(c['parameters'][:3] == ['estrela', 'est', '='] and c['parameters'][3] == '"dentro"' for c in e.get('conditions', []))
              and any(a['parameters'][:3] == ['estrela', 'espera', '-'] for a in e.get('actions', []))]
    (sai,) = den['events']
    den['actions'].append(setn('estrela', 'gdy', '=', 'sin(estrela.fase)'))  # condição por estrela só com variável do objeto
    sai['conditions'].append(num('estrela', 'gdy', '<=', 'deus.buraco_chuva_lim'))
    chuva = ev([num('estrela', 'espera', '<=', '0'), num('estrela', 'gdy', '>', 'deus.buraco_chuva_lim')],
               [sets('estrela', 'est', 'grav'), setn('estrela', 'op', '=', '1'), setn('estrela', 'tt', '=', '0'),
                setn('estrela', 'x_', '=', f'{NX} + RandomFloatInRange(0, 2 * deus.buraco_chuva_larg) - deus.buraco_chuva_larg'),
                setn('estrela', 'y_', '=', '0 - CameraHeight("Estrelas", 0) / 2 - deus.estrela_margem * deus.buraco_chuva_borda'),
                setn('estrela', 'gvx', '=', '0'), setn('estrela', 'gvy', '=', 'deus.buraco_chuva_vel')])
    den['events'].append(chuva)


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'buraco_chuva_vel' for v in objeto(d, 'deus')['variables']), 't298')
