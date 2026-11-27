"""Arte do ofanim (o "trono": rodas dentro de rodas cheias de olhos, asas, o grande olho azul e uma coroa de fogo).

Redesenho das animações idle (fechado), ataque (aberto, atirando o anel de luz) e morte, com os mesmos nomes de
arquivo, o mesmo tamanho (384 x 384) e a mesma quantidade de quadros (12 cada), então o jogo.json não muda.
Pixel art desenhada em 128 x 128 e ampliada 3x com NEAREST, com contorno escuro e a paleta dos anjos
(a mesma de tools/arte_deus.py). Sem pontilhado: cada material é pintado em faixas chapadas de cor.

- Fogo: línguas de fogo pontudas que saem para fora em volta do anjo, em faixas (vermelho escuro por fora,
  vermelho, laranja, amarelo e branco quente por dentro, cada faixa com o mesmo recorte de línguas, menor).
  As línguas andam em volta (um espaço de língua por laço, então o laço emenda), crescem e encolhem cada uma no
  seu ritmo e se curvam no sentido do giro.
- Asas: quatro asas nas diagonais, atrás das rodas, cada uma um leque de penas com contorno (no idle batem de leve,
  recolhidas no ataque, para o fogo crescer em volta).
- Rodas: três anéis de ouro em 3D (um de frente e dois inclinados, cruzados), desenhados por raio em cada pixel,
  com a borda aparecendo quando o anel está inclinado. Os olhos dos anéis ficam a intervalos iguais, todos com o
  mesmo desenho (contorno, branco, íris azul, pupila), achatados junto com o anel, e andam em volta do anel de
  quadro em quadro (um olho por laço no idle, então o laço emenda).
- Olho central: o foco. No idle meio aberto; no ataque as rodas crescem e se abrem, o olho
  arregala com um halo de raios brancos e o fogo cresce e clareia, para o jogador ver que ele vai atirar.
- Morte: o anjo inteiro num clarão branco que encolhe para o centro e some, sem nada sair da silhueta
  (o estouro de luz é o emissor anjo_morte_luz do jogo).

Gerador de arte (não mexe no jogo.json):  python3 tools/arte_ofanim.py
"""
import math, os
import numpy as np
from PIL import Image

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASTA = os.path.join(RAIZ, 'assets/inimigos/ceu/ofanim')
N = 128            # resolução nativa
ESC = 3            # ampliação (384 x 384)
QUADROS = 12

C = dict(
    contorno=(36, 21, 14), escuro=(18, 13, 24),
    ouro0=(122, 74, 24), ouro1=(176, 122, 38), ouro2=(223, 174, 66), ouro3=(247, 217, 122), ouro4=(255, 243, 184),
    pena0=(90, 78, 72), pena1=(140, 127, 114), pena2=(194, 181, 162), pena3=(230, 220, 203), pena4=(251, 247, 238),
    azul0=(20, 60, 130), azul1=(47, 127, 208), azul2=(124, 198, 255), branco=(255, 255, 255),
    creme=(255, 244, 200),
    fogo0=(120, 24, 22), fogo1=(200, 52, 30), fogo2=(244, 122, 36), fogo3=(255, 200, 66), fogo4=(255, 246, 206),
)
OURO = [C['ouro0'], C['ouro1'], C['ouro2'], C['ouro3'], C['ouro4']]
PENA = [C['pena1'], C['pena2'], C['pena3'], C['pena4']]
FOGO = [C['fogo0'], C['fogo1'], C['fogo2'], C['fogo3'], C['fogo4']]


def faixas(v, cores):
    """Cor chapada por faixa (v de 0 a 1), sem pontilhado."""
    i = np.clip((np.asarray(v) * len(cores)).astype(int), 0, len(cores) - 1)
    return np.array(cores, np.uint8)[i]


def dilata(m):
    d = m.copy()
    d[1:] |= m[:-1]; d[:-1] |= m[1:]; d[:, 1:] |= m[:, :-1]; d[:, :-1] |= m[:, 1:]
    return d


def suave(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


class Tela:
    def __init__(self):
        self.yy, self.xx = np.mgrid[0:N, 0:N].astype(float) + 0.5
        self.x, self.y = self.xx - N / 2, self.yy - N / 2      # centro exato da imagem
        self.d = np.hypot(self.x, self.y)
        self.ang = np.arctan2(self.y, self.x)
        self.rgb = np.zeros((N, N, 3), np.uint8)
        self.a = np.zeros((N, N), bool)

    def pinta(self, m, cor):
        cor = np.asarray(cor, np.uint8)
        self.rgb[m] = cor if cor.ndim == 1 else cor[m]
        self.a |= m

    def camada(self, m, cor):
        self.pinta(dilata(m) & ~m, C['contorno'])
        self.pinta(m, cor)

    def img(self):
        limpa_xadrez(self.rgb, self.a)
        im = np.dstack([self.rgb, (self.a * 255).astype(np.uint8)])
        return Image.fromarray(im, 'RGBA').resize((N * ESC, N * ESC), Image.NEAREST)


def limpa_xadrez(rgb, a):
    """Desfaz qualquer xadrez 2x2 (A B / B A) que sobrou onde duas linhas diagonais de 1 px se cruzam:
    o pixel de baixo à direita copia o vizinho da esquerda, então nada no desenho parece pontilhado."""
    for _ in range(20):
        c = rgb.astype(np.int64)
        c = c[..., 0] * 65536 + c[..., 1] * 256 + c[..., 2]
        p, q, r, s = c[:-1, :-1], c[:-1, 1:], c[1:, :-1], c[1:, 1:]
        op = a[:-1, :-1] & a[:-1, 1:] & a[1:, :-1] & a[1:, 1:]
        chk = op & (p == s) & (q == r) & (p != q)
        if not chk.any():
            return
        ys, xs = np.nonzero(chk)
        rgb[ys + 1, xs + 1] = rgb[ys + 1, xs]


def dang(a, b):
    """Diferença de ângulo em (-pi, pi]."""
    return np.angle(np.exp(1j * (a - b)))


# ------------------------------------------------------------------ fogo
LINGUAS = 11
_rng = np.random.RandomState(7)
L_COMP = 0.75 + 0.25 * _rng.rand(LINGUAS)          # comprimento relativo de cada língua
L_LARG = 0.85 + 0.3 * _rng.rand(LINGUAS)           # largura relativa
L_FASE = _rng.rand(LINGUAS) * 2 * math.pi
L_RITMO = _rng.choice([1, 2], LINGUAS)              # ciclos por laço (inteiro: o laço emenda)


def perfil_fogo(t, ang, q, comp, base_frac=0.0):
    """Altura das línguas em cada direção: o máximo de línguas pontudas (lados côncavos)."""
    passo = 2 * math.pi / LINGUAS
    h = np.zeros_like(ang)
    for k in range(LINGUAS):
        centro = k * passo + passo * q / QUADROS            # andam uma língua por laço
        fl = 0.62 + 0.38 * math.sin(2 * math.pi * L_RITMO[k] * q / QUADROS + L_FASE[k])
        Lk = comp * L_COMP[k] * fl
        w = passo * 0.62 * L_LARG[k]
        u = np.clip(1 - np.abs(dang(ang, centro)) / w, 0, 1)
        h = np.maximum(h, Lk * u ** 1.7)
        # língua menor entre duas grandes, fora de fase
        centro2 = centro + passo / 2
        fl2 = 0.55 + 0.45 * math.sin(2 * math.pi * q / QUADROS * 2 + L_FASE[k] + 2.1)
        u2 = np.clip(1 - np.abs(dang(ang, centro2)) / (w * 0.6), 0, 1)
        h = np.maximum(h, 0.5 * comp * fl2 * u2 ** 1.7)
    return h


def fogo(t, q, base, comp, curva, calor=0.0):
    """Coroa de fogo em cinco faixas; cada faixa é o mesmo recorte de línguas, mais baixo e mais para dentro."""
    for i, cor in enumerate(FOGO):
        rb = base - 1.3 * i
        s = 1 - 0.2 * i * (1 - 0.45 * calor)     # com calor (ataque) as faixas claras sobem nas línguas
        # a língua se curva: quanto mais para fora, mais o ângulo atrasa (no sentido do giro)
        ang = t.ang + curva * np.clip(t.d - rb, 0, None) / max(comp, 1)
        h = perfil_fogo(t, ang, q, comp * s)
        m = (t.d < rb + h) & (t.d < N / 2 - 1.5)
        if i == 0:
            t.camada(m, cor)
        else:
            t.pinta(m, cor)


# ------------------------------------------------------------------ asas
def asas(t, abre, bate):
    """Quatro asas nas diagonais, atrás das rodas: cada uma um leque de quatro penas com ponta, contornadas,
    com o lado da luz e o da sombra em duas faixas chapadas e a raiz mais escura."""
    penas = 4
    for k in range(4):
        base = math.pi / 4 + k * math.pi / 2
        meia = 0.30 - 0.05 * abre + 0.03 * bate      # meia abertura do leque (rad)
        ponta = 53 - 3 * abre                        # raio da ponta da pena do meio
        r0 = 12
        da = dang(t.ang, base)
        for j in (0, 3, 1, 2):                         # as das pontas atrás, as do meio na frente
            c = (j + 0.5) / penas * 2 - 1              # centro da pena em -1..1 do leque
            larg = 1.0 / penas                         # meia largura da pena em fração do leque
            x = (da / meia - c) / larg                 # -1..1 dentro da pena
            x = x * (1 - 0.25 * (abs(c) > 0.5))        # as penas de fora um pouco mais largas
            topo = ponta - 7 * c * c - 5 * np.abs(x) ** 1.5
            m = (np.abs(x) <= 1.15) & (t.d >= r0) & (t.d <= topo)
            v = np.where(x < 0, 0.7, 0.3)              # luz de um lado, sombra do outro
            v = np.where(t.d < r0 + 10, 0.05, v)       # raiz escura
            t.camada(m, faixas(v, PENA))


# ------------------------------------------------------------------ rodas
def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


class Anel:
    def __init__(self, R, w, esp, m, olhos, giro):
        self.R, self.w, self.esp = R, w, esp
        self.e1, self.e2, self.n = m @ [1, 0, 0], m @ [0, 1, 0], m @ [0, 0, 1]
        self.olhos, self.giro = olhos, giro


def rodas(t, aneis):
    """Desenha os anéis por raio (ortográfico, o observador em +z), com z-buffer, faixas de ouro e olhos."""
    zbuf = np.full((N, N), -1e9)
    qual = np.full((N, N), -1)
    parte = np.zeros((N, N), int)       # 1 = face, 2 = borda
    uu = np.zeros((N, N)); ss = np.zeros((N, N))
    for i, an in enumerate(aneis):
        n = an.n
        if abs(n[2]) < 0.05:
            continue
        hits = []
        for c in (-an.esp / 2, an.esp / 2):
            z = (c - n[0] * t.x - n[1] * t.y) / n[2]
            p = np.stack([t.x, t.y, z], -1)
            pu, pv = p @ an.e1, p @ an.e2
            r = np.hypot(pu, pv)
            hits.append((z, r, np.arctan2(pv, pu)))
        (z1, r1, a1), (z2, r2, a2) = hits
        dentro = lambda r: (r >= an.R - an.w) & (r <= an.R + an.w)
        cand = []
        for z, r, a in hits:
            cand.append((np.where(dentro(r), z, -1e9), 1, a, r - an.R))
        for borda in (an.R + an.w, an.R - an.w):     # bordas de fora e de dentro (o anel tem espessura)
            cruza = (r1 - borda) * (r2 - borda) < 0
            f = np.clip((borda - r1) / np.where(cruza, r2 - r1, 1), 0, 1)
            z = z1 + (z2 - z1) * f
            cand.append((np.where(cruza, z, -1e9), 2, a1, np.full_like(r1, borda - an.R)))
        for z, p, a, s in cand:
            frente = z > zbuf
            zbuf = np.where(frente, z, zbuf)
            qual = np.where(frente, i, qual)
            parte = np.where(frente, p, parte)
            uu = np.where(frente, a, uu)
            ss = np.where(frente, s, ss)
    vis = qual >= 0
    # contorno: em volta de cada anel, desenhado sobre o que estiver atrás
    cont = np.zeros((N, N), bool)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        qv = np.roll(np.roll(qual, dy, 0), dx, 1)
        zv = np.roll(np.roll(zbuf, dy, 0), dx, 1)
        pv = np.roll(np.roll(parte, dy, 0), dx, 1)
        cont |= (qv >= 0) & ((qual < 0) | ((qual != qv) & (zv > zbuf + 0.5)))
        cont |= (qv >= 0) & (qual == qv) & (pv != parte) & (parte == 2) & (zv > zbuf)
    # faixas de ouro: luz de cima à esquerda, mais claro no meio da face
    luz = (-t.x - t.y) / (math.sqrt(2) * 48)
    v = np.zeros((N, N))
    for i, an in enumerate(aneis):
        mi = qual == i
        s = np.abs(ss) / an.w
        vf = 0.5 + 0.35 * luz + 0.22 * (s < 0.45) - 0.12 * (s > 0.8)
        v = np.where(mi & (parte == 1), vf, v)
        v = np.where(mi & (parte == 2), 0.12 + 0.2 * (luz > 0), v)
    t.pinta(vis, faixas(v, OURO))
    # olhos dos anéis: em coordenadas da face (arco x raio), então achatam junto com o anel
    olho = np.zeros((N, N), bool); iris = np.zeros((N, N), bool); pup = np.zeros((N, N), bool)
    centros = []
    for i, an in enumerate(aneis):
        mi = (qual == i) & (parte == 1)
        meio = 4.6
        alto = an.w * 0.62
        for k in range(an.olhos):
            ak = 2 * math.pi * k / an.olhos + an.giro
            tt = dang(uu, ak) * an.R
            s = ss
            fr = np.clip(tt / meio, -1, 1)
            dentro = (np.abs(tt) <= meio) & (np.abs(s) <= alto * (1 - fr ** 2) ** 0.8)
            olho |= mi & dentro
            di = np.hypot(tt, s)
            iris |= mi & dentro & (di <= 2.0)
            pup |= mi & dentro & (di <= 0.9)
            # centro do olho na tela, para garantir a íris mesmo achatado
            p = an.R * (math.cos(ak) * an.e1 + math.sin(ak) * an.e2)
            p2 = p + an.n * an.esp / 2 * (1 if an.n[2] > 0 else -1)
            centros.append((i, p2))
    t.pinta(dilata(olho) & vis & ~olho, C['contorno'])
    t.pinta(olho, C['creme'])
    t.pinta(iris, C['azul1'])
    t.pinta(pup, C['escuro'])
    for i, p in centros:
        px, py = int(math.floor(p[0] + N / 2)), int(math.floor(p[1] + N / 2))
        if 0 <= px < N and 0 <= py < N and olho[py, px] and qual[py, px] == i and not pup[py, px]:
            t.pinta((t.xx == px + 0.5) & (t.yy == py + 0.5), C['azul1'])
    t.pinta(cont, C['contorno'])


# ------------------------------------------------------------------ olho central
def amendoa(t, larg, alt):
    if alt <= 0:
        return np.zeros((N, N), bool)
    r = (larg ** 2 / 4 + alt ** 2) / (2 * alt)
    return ((t.x ** 2 + (t.y - (-alt + r)) ** 2 <= r * r) & (t.x ** 2 + (t.y - (alt - r)) ** 2 <= r * r))


def halo(t, forca, q):
    """Halo de luz em volta do olho (ataque): disco branco e oito raios pontudos que giram, por cima das rodas."""
    raio = 16 + 13 * forca
    a = t.ang + q * math.pi / 16
    lad = np.abs(dang(a * 8, 0)) / 8 * t.d            # distância (px) até o eixo do raio mais próximo
    m = (t.d < raio) & (lad < 2.6 * (1 - t.d / raio) + 0.5)
    disco = t.d < 14 + 2 * forca
    m |= disco
    t.camada(m, faixas(np.where(disco & (t.d > 12 + 2 * forca), 0.3, 0.8), [C['azul2'], C['branco']]))


def olho_central(t, aberto, brilho, olhar=(0.0, 0.0)):
    # pálpebra de ouro em volta
    lid = amendoa(t, 30, 9 + 5 * aberto)
    vl = 0.45 + 0.4 * (-t.y / 14) + 0.3 * (np.hypot(t.x, t.y * 1.6) < 10)
    t.camada(lid, faixas(vl + 0.15 * brilho, OURO))
    alt = max(0.6, 10 * aberto)
    esc = amendoa(t, 25, alt)
    t.camada(esc, faixas(0.55 + 0.35 * (-t.y / 9) + 0.3 * brilho, [C['pena2'], C['pena3'], C['creme'], C['branco']]))
    ox, oy = olhar
    ri = 6.6 + 0.8 * brilho
    di = np.hypot(t.x - ox, t.y - oy)
    vi = 0.2 + 0.6 * (1 - di / ri) + 0.3 * ((t.y - oy) > ri * 0.35) + 0.25 * brilho
    t.pinta(esc & (di <= ri), faixas(vi, [C['azul0'], C['azul1'], C['azul1'], C['azul2']]))
    t.pinta(esc & (di <= ri) & (di > ri - 1.1), C['azul0'])
    t.pinta(esc & (di <= 2.6 - 0.8 * brilho), C['escuro'])
    t.pinta(esc & (np.hypot(t.x - ox + 2.3, t.y - oy + 2.3) <= 1.3), C['branco'])
    if aberto < 0.2:     # fechado: uma linha de cílios
        t.pinta(dilata(esc) | ((np.abs(t.y) < 0.6) & (np.abs(t.x) < 12)), C['contorno'])


# ------------------------------------------------------------------ quadros
def quadro(q, abre, ataque=False, forca=0.0):
    t = Tela()
    um = 2 * math.pi
    if ataque:
        base, comp = 46, 15 + 4 * forca
    else:
        base, comp = 46, 15
    fogo(t, q, base, comp, curva=-0.32, calor=forca if ataque else 0.0)
    asas(t, abre, math.sin(um * q / QUADROS) if not ataque else 0)
    # rodas: de frente (12 olhos) e duas inclinadas cruzadas (8 olhos), que se abrem para fora no ataque
    giro_a = (2 * math.pi / 12) * q / QUADROS
    giro_b = (2 * math.pi / 8) * q / QUADROS
    if ataque:   # no ataque giram mais depressa (2 olhos por laço)
        giro_a *= 2; giro_b *= 2
    inc = math.radians(62 - 10 * abre)
    ra, rb = 37 + 3 * abre, 26 + 5 * abre
    aneis = [
        Anel(ra, 4.2, 2.6, rot_x(math.radians(8)), 12, giro_a),
        Anel(rb, 3.6, 2.4, rot_z(math.radians(45)) @ rot_x(inc), 8, -giro_b),
        Anel(rb, 3.6, 2.4, rot_z(math.radians(45)) @ rot_y(inc), 8, giro_b),
    ]
    rodas(t, aneis)
    if ataque and forca > 0:
        halo(t, forca, q)
    if ataque:
        olho_central(t, 0.6 + 0.4 * abre, brilho=forca)
    else:
        f = um * q / QUADROS
        olho_central(t, 0.6, 0.0, olhar=(1.2 * math.sin(f), 0.6 * math.sin(2 * f)))
    # contorno externo de tudo
    t.pinta(dilata(t.a) & ~t.a, C['contorno'])
    return t.img()


def morte(base, n):
    """Clarão branco do anjo inteiro que encolhe para o centro da imagem e some (nada sai da silhueta).
    Feito na resolução nativa, para os pixels continuarem do mesmo tamanho dos outros quadros."""
    nat = np.array(base)[::ESC, ::ESC].astype(float)
    out = []
    for f in range(n):
        k = f / (n - 1)
        branco = 0.85 if f == 0 else max(0.0, 1.0 - 0.35 * k)
        escala = 1.0 if f == 0 else 1.0 - 0.8 * k ** 0.9
        alfa = 1.0 if f == 0 else 1.0 - 0.75 * k
        im = nat.copy()
        im[..., :3] = im[..., :3] * (1 - branco) + np.array([255, 252, 236]) * branco
        im[..., 3] *= alfa
        img = Image.fromarray(im.clip(0, 255).astype(np.uint8), 'RGBA')
        if escala < 1:
            nw = max(2, 2 * round(N * escala / 2))          # par, para ficar no centro exato
            peq = img.resize((nw, nw), Image.NEAREST)
            img = Image.new('RGBA', (N, N), (0, 0, 0, 0))
            img.paste(peq, ((N - nw) // 2, (N - nw) // 2))
        arr = np.array(img)
        rgb = arr[..., :3].copy()
        limpa_xadrez(rgb, arr[..., 3] > 0)
        arr[..., :3] = rgb
        out.append(Image.fromarray(arr, 'RGBA').resize((N * ESC, N * ESC), Image.NEAREST))
    return out


def main():
    os.makedirs(PASTA, exist_ok=True)
    idle = [quadro(q, 0.0) for q in range(QUADROS)]
    # ataque: abre nos primeiros quadros e fica aberto (sem laço, termina aberto)
    abre = [suave(q / 4) for q in range(QUADROS)]
    ataque = [quadro(q, abre[q], ataque=True, forca=abre[q] * (0.85 + 0.15 * math.sin(q * 1.7)))
              for q in range(QUADROS)]
    for nome, quadros in (('idle', idle), ('ataque', ataque), ('morte', morte(idle[0], QUADROS))):
        for i, im in enumerate(quadros):
            im.save(os.path.join(PASTA, f'{nome}_{i:02d}.png'))
    print('ofanim: idle, ataque e morte em', PASTA)


if __name__ == '__main__':
    main()
