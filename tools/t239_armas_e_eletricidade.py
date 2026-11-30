"""Tarefa 239: armas mais parelhas e Eletricidade para todas.

Armas (dano por segundo contínuo, com recarga, sem upgrades; alvo ~85-100):
- lanca: dano_explosao 90 -> 130 e raio 150 -> 180 (61 -> ~87, e pega mais gente no grupo);
- sniper: dano 125 -> 175 (77 -> ~108; com vida_inimigos_mult 2.5 os comuns têm 125-350 e 125 não matava nenhum de
  um tiro; 175 mata os de 150 e precisa de 2 nos mais fortes);
- doze: dano por bago 11 -> 12 e queda_fim 450 -> 600 (perto: 82 -> ~90; longe perdia dois terços cedo demais);
- pistola: dano 26 -> 29 (78 -> ~87).
Eletricidade: cada bala só se ligava à anterior se estivessem a até pato.eletro_alcance (260 px), e a distância entre
balas seguidas é velocidade da bala x espera entre tiros: minigun 200, mp5 130 e os bagos da doze ligavam; m4 286,
pistola 375, lanca 810 e sniper 5500 nunca. Agora cada bala leva projetil.eletro_alc = Arma.valocidade_bala *
Arma.cooldown_base * pato.eletro_folga (1.3) e a ligação vale até max(pato.eletro_alcance, esse valor): toda arma liga
as próprias balas. O dano do raio continua o mesmo (pato.eletro_dano por nível).
Cada número só muda se ainda estiver no valor de antes.
Rodar uma vez:  python3 tools/t239_armas_e_eletricidade.py
"""
import uuid
from gd_mig import *

MUDA = [('lanca', 'dano_explosao', 90, 130), ('lanca', 'raio', 150, 180), ('sniper', 'dano', 125, 175),
        ('doze', 'dano', 11, 12), ('doze', 'queda_fim', 450, 600), ('pistola', 'dano', 26, 29)]
FOLGA = 1.3


def num(nome, valor):
    return {'name': nome, 'persistentUuid': str(uuid.uuid4()), 'type': 'number', 'value': valor}


def migra(d):
    for obj, nome, velho, novo in MUDA:
        v = next(x for x in objeto(d, obj)['variables'] if x['name'] == nome)
        if v['value'] == velho:
            v['value'] = novo

    objeto(d, 'pato')['variables'].append(num('eletro_folga', FOLGA))
    objeto(d, 'projetil')['variables'].append(num('eletro_alc', 0))
    d['variables'].append(num('eletro_alc', 0))

    C = folha(d, 'Combate')['events']
    nasce = C[3]['events'][0]['events'][0]
    assert nasce.get('object') == 'projetil' and nasce['conditions'][0]['parameters'][:3] == ['projetil', 'iniciado', 'False']
    nasce['actions'].append(X('SetNumberObjectVariable', 'projetil', 'eletro_alc', '=',
                              'Arma.valocidade_bala * Arma.cooldown_base * pato.eletro_folga'))

    el = C[9]['events'][1]
    assert 'upgrades.eletricidade' in json.dumps(el['conditions'])
    cada = el['events'][1]
    assert cada.get('object') == 'projetil'
    cada['actions'].append(X('SetNumberVariable', 'eletro_alc', '=', 'projetil.eletro_alc'))
    perto = cada['events'][0]['events'][0]
    assert perto['conditions'][0]['parameters'] == ['eletro_len', '<=', 'pato.eletro_alcance']
    perto['conditions'][0]['parameters'][2] = 'max(pato.eletro_alcance, eletro_alc)'


if __name__ == '__main__':
    roda(migra, lambda d: any(v['name'] == 'eletro_folga' for v in objeto(d, 'pato')['variables']), 't239')
