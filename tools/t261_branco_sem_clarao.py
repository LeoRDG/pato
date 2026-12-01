"""Tarefa 261: o buraco branco não pulsa mais quando o feixe revela o negro.
O clarão do horizonte (juizo_flare, t164) também valia para o branco: o raio do disco e do brilho ia a (1 + flare),
dobrava e voltava em juizo_horizonte_t, e ganhava um anel. Agora o clarão fica só no negro: no branco o tamanho é só
juizo_branco_s e o anel não aparece.
Rodar uma vez:  python3 tools/t261_branco_sem_clarao.py
"""
from gd_mig import *

TROCAS = [
    ('PrimitiveDrawing::Circle', 'juizo_buracos', 3,
     'deus.juizo_buraco_raio * (1 + deus.juizo_flare) * deus.juizo_branco_s', 'deus.juizo_buraco_raio * deus.juizo_branco_s'),
    ('ScalableCapability::ScalableBehavior::SetValue', 'juizo_branco_luz', 3,
     'deus.juizo_buraco_raio * (1 + deus.juizo_flare) * deus.juizo_branco_s * deus.juizo_branco_halo_escala / deus.juizo_branco_luz_miolo',
     'deus.juizo_buraco_raio * deus.juizo_branco_s * deus.juizo_branco_halo_escala / deus.juizo_branco_luz_miolo'),
    ('PrimitiveDrawing::OutlineOpacity', 'juizo_buracos', 2, 'deus.juizo_buraco_op * deus.juizo_flare', '0'),
    ('PrimitiveDrawing::OutlineSize', 'juizo_buracos', 2, 'deus.juizo_horizonte_esp * (1 + deus.juizo_flare)', '0'),
]


def evento_branco(d):
    j = acha(acha(folha(d, 'InimigosParaiso')['events'], 'Deus')['events'], 'Juízo: o feixe')
    (e,) = [e for e in todos(j['events'])
            if any(a['type']['value'] == 'SetXY' and a['parameters'][0] == 'juizo_branco_luz' for a in e.get('actions', []))]
    return e


def migra(d):
    acts = evento_branco(d)['actions']
    for tipo, obj, i, velho, novo in TROCAS:
        (a,) = [a for a in acts if a['type']['value'] == tipo and a['parameters'][0] == obj]
        assert a['parameters'][i] == velho, (tipo, a['parameters'][i])
        a['parameters'][i] = novo


if __name__ == '__main__':
    roda(migra, lambda d: 'juizo_flare' not in json.dumps(evento_branco(d)['actions']), 't261')
