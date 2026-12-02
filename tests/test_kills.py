"""Teste: a tela de fim de fase mostra KILLS (tools/t245_kills.py)."""
import os

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def test_kills_na_tela_de_fim():
    t = open(os.path.join(RAIZ, 'jogo.json'), encoding='utf-8').read()
    assert '\\"KILLS (\\" + F.abates' in t
    assert '"ABATES (' not in t   # a tradução da recusa ABATES DEMAIS (t254) pode ficar
