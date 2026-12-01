"""Arte das estrelas do céu (objeto estrela) no estilo das partículas da apresentação (ci/slides, último slide antes do
trailer): quadrado de pixel cheio, borda dura, sem brilho em volta. A cor vem do ChangeColor do jogo (a arte é branca)
e o tamanho final da profundidade (t254). Substitui a arte redonda de tools/arte_estrelas.py.
Gerador de arte (roda uma vez; não mexe no jogo.json):  python3 tools/arte_estrelas_quadradas.py
"""
import os
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(RAIZ, 'assets/paraiso/deus')

if __name__ == '__main__':
    for nome, lado in (('estrela_p', 4), ('estrela_g', 6)):
        Image.new('RGBA', (lado, lado), (255, 255, 255, 255)).save(os.path.join(P, f'{nome}.png'))
    print('ok')
