"""Tarefa 310: remove a animação de engolir o pato (t305): ele volta a ser teletransportado na hora do buraco negro para o branco.
Remove os eventos "dentro"/"fora", as variáveis pato.eng* e deus.juizo_eng_*; o evento de contato volta a fazer o SetXY para o branco
(juizo_branco_dx/dy), zerar o voo, criar as quebras de escudo e tocar o som. A lente na camada base fica.
Rodar uma vez:  python3 tools/t310_tira_engolir_do_pato.py
"""
import json
from gd_mig import *


def migra(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    evs = j['events']
    (e4,) = [e for e in evs if any(c['parameters'][:3] == ['pato', 'eng', '='] and c['parameters'][3] == '""' for c in e.get('conditions', []))
             and 'juizo_buraco_raio' in json.dumps(e['conditions'])]
    (entra,) = [e for e in evs if any(c['parameters'][:3] == ['pato', 'eng', '='] and c['parameters'][3] == '"dentro"' for c in e.get('conditions', []))]
    (sai,) = [e for e in evs if any(c['parameters'][:3] == ['pato', 'eng', '='] and c['parameters'][3] == '"fora"' for c in e.get('conditions', []))]
    resto = [a for a in entra['events'][0]['actions']
             if a['type']['value'] in ('Create', 'ChangePlan', 'PlaySound') or a['parameters'][:3] in (['pato', 'voo_vx', '='], ['pato', 'voo_vy', '='])]
    assert len(resto) == 7, len(resto)
    e4['conditions'] = [c for c in e4['conditions'] if c['parameters'][:2] != ['pato', 'eng']]
    e4['actions'] = [X('SetXY', 'pato', '=', 'CameraCenterX("", 0) + deus.juizo_branco_dx - pato.Width() / 2', '=',
                       'CameraCenterY("", 0) + deus.juizo_branco_dy - pato.Height() / 2')] + resto
    evs.remove(entra)
    evs.remove(sai)
    pato = objeto(d, 'pato')
    pato['variables'] = [v for v in pato['variables'] if not v['name'].startswith('eng')]
    deus = objeto(d, 'deus')
    deus['variables'] = [v for v in deus['variables'] if not v['name'].startswith('juizo_eng_')]


if __name__ == '__main__':
    roda(migra, lambda d: not any(v['name'] == 'juizo_eng_tempo' for v in objeto(d, 'deus')['variables']), 't310')
