"""Tarefa 321: ao entrar na corrente de luz que levanta o pato (Paraíso), os pulos no ar voltam (ResetAirJumpCounter do
AdvancedJump), a cada quadro em que a corrente o levanta. Rodar uma vez:  python3 tools/t321_corrente_devolve_pulos.py
"""
from gd_mig import *

ACAO = 'AdvancedJump::AdvancedJump::ResetAirJumpCounter'


def migra(d):
    alvo = [e for e in todos(cena(d, 'Paraiso')['events'])
            if any(a['type']['value'] == 'SetY' and a['parameters'][0] == 'pato' and 'corrente_luz.forca' in a['parameters'][-1] for a in e.get('actions', []))]
    assert len(alvo) == 1, len(alvo)
    alvo[0]['actions'].append(X(ACAO, 'pato', 'AdvancedJump'))


if __name__ == '__main__':
    roda(migra, lambda d: any(a['type']['value'] == ACAO for e in todos(cena(d, 'Paraiso')['events']) for a in e.get('actions', [])), 't321')
