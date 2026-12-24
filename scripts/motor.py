"""Motor de desenho dos GIFs do perfil (Pillow + numpy)."""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

AQUI = Path(__file__).parent
SAIDA = AQUI.parent / "assets"
S = 2  # superamostragem
TAU = math.tau

OSSO, AREIA, OCRE = (250, 234, 206), (232, 178, 112), (206, 124, 58)
FERRUGEM, CAFE, NOITE = (142, 66, 30), (58, 27, 17), (24, 13, 13)
AZUL = (74, 176, 255)


def mix(a, b, t):
    t = max(0, min(1, t))
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def fonte(tam, peso=600):
    return ImageFont.truetype(str(AQUI / "fonts" / f"saira-{peso}.woff"), int(tam * S))


class Tela:
    """ImageDraw em coordenadas finais, desenhado em S vezes o tamanho."""
    def __init__(self, img):
        self.img, self.d = img, ImageDraw.Draw(img)

    def pol(self, pts, cor):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=cor)

    def lin(self, pts, cor, w=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=cor, width=max(1, round(w * S)), joint="curve")

    def circ(self, x, y, r, cor, ry=None):
        ry = ry or r
        self.d.ellipse([(x - r) * S, (y - ry) * S, (x + r) * S, (y + ry) * S], fill=cor)

    def ret(self, x0, y0, x1, y1, cor):
        self.d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=cor)

    def arco(self, x, y, r, a0, a1, cor, w):
        self.lin([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 40)),
                   y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 40))) for i in range(41)], cor, w)

    def txt(self, x, y, s, tam, cor=OSSO, peso=600, anc="ls", esp=0):
        f = fonte(tam, peso)
        if not esp:
            self.d.text((x * S, y * S), s, font=f, fill=cor, anchor=anc)
            return
        for c in s:
            self.d.text((x * S, y * S), c, font=f, fill=cor, anchor="ls")
            x += f.getlength(c) / S + esp


def largura(s, tam, peso=600):
    return fonte(tam, peso).getlength(s) / S


def ceu(w, h, topo, base, sol=None, faixas=14):
    """Degradê em faixas chapadas, com halos em volta do sol."""
    yy, xx = np.mgrid[0:h * S, 0:w * S].astype(np.float32) / S
    t = np.floor(yy / h * faixas) / faixas
    a = np.array(topo, np.float32) * (1 - t[..., None]) + np.array(base, np.float32) * t[..., None]
    if sol:
        sx, sy, r, cor = sol
        dist = np.hypot(xx - sx, yy - sy)
        for k in range(3, 0, -1):
            m = dist < r * (1 + k * .42)
            a[m] = a[m] * .87 + np.array(cor, np.float32) * .13
        a[dist < r] = cor
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def crista(w, pontos):
    """Perfil suave y(x) por interpolação cossenoidal."""
    x = np.arange(w * S) / S
    px, py = zip(*pontos)
    i = np.clip(np.searchsorted(px, x, side="right") - 1, 0, len(px) - 2)
    px, py = np.array(px, float), np.array(py, float)
    t = np.clip((x - px[i]) / (px[i + 1] - px[i]), 0, 1)
    t = (1 - np.cos(t * math.pi)) / 2
    return py[i] * (1 - t) + py[i + 1] * t


def duna(img, pontos, claro, escuro, picos=(), ondas=True, seed=1):
    """Duna com luz de um lado, sombra do outro e marcas de vento."""
    a = np.asarray(img).astype(np.float32).copy()
    h, w = a.shape[:2]
    y0 = crista(w // S, pontos)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) / S
    prof = yy - y0[None, :]
    m = prof >= 0
    t = np.clip(prof / max(40, h / S - min(p[1] for p in pontos)), 0, 1)
    t = np.floor(t * 9) / 9
    cor = np.array(claro, np.float32) * (1 - t[..., None]) + np.array(escuro, np.float32) * t[..., None]
    for px, larg in picos:
        topo = float(np.interp(px, np.arange(w) / S, y0))
        q = yy - topo
        borda = px - q * .55 + np.sin(q / 23) * 9
        s = (xx > borda) & (xx < px + larg * (1 - q / (larg * 1.1))) & (q > 0)
        cor[s] = cor[s] * .5 + np.array(escuro, np.float32) * .5
    if ondas:
        o = np.sin((prof * 1.0 + np.sin(xx / 47 + seed) * 5 + np.sin(xx / 19 + seed * 2) * 1.6) * .55)
        r = (o > .93) & (prof > 7)
        cor[r] = cor[r] * .9 + np.array(escuro, np.float32) * .1
    a[m] = cor[m]
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


def escurecer(img, x0, y0, x1, y1, cor, f0, f1, vertical=False, passos=16):
    """Véu em degradê para dar contraste ao texto."""
    a = np.asarray(img).astype(np.float32).copy()
    r = a[int(y0 * S):int(y1 * S), int(x0 * S):int(x1 * S)]
    n = r.shape[0 if vertical else 1]
    f = np.floor((f0 + (f1 - f0) * np.arange(n) / n) * passos) / passos
    f = f[:, None, None] if vertical else f[None, :, None]
    r[:] = r * (1 - f) + np.array(cor, np.float32) * f
    return Image.fromarray(a.clip(0, 255).astype(np.uint8))


# ---------- personagens e máquinas ----------
def verme(c, caminho, raio, fase=0., claro=(214, 146, 86), escuro=(66, 31, 20), aneis=34, luz=-1):
    """Corpo cilíndrico em anéis. caminho(u) e raio(u), u de 0 (cauda) a 1 (cabeça)."""
    n = aneis * 4
    P = [caminho(i / n) for i in range(n + 1)]
    N = []
    for i in range(n + 1):
        a, b = P[max(0, i - 1)], P[min(n, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy) or 1
        N.append((-dy / l, dx / l))
    fx = 9
    for i in range(n):
        dentro = ((i / 4 + fase) % 1)
        sulco = .52 if dentro < .24 else (1.1 if dentro < .5 else 1.)
        r0, r1 = raio(i / n), raio((i + 1) / n)
        gordo = 1 + .035 * math.sin(dentro * math.pi)
        for k in range(fx):
            a, b = -1 + 2 * k / fx, -1 + 2 * (k + 1) / fx
            meio = (a + b) / 2 * luz
            lum = max(0, math.cos((meio - .38) * 1.45)) * sulco
            q = [(P[j][0] + N[j][0] * r * e * gordo, P[j][1] + N[j][1] * r * e * gordo)
                 for j, r, e in ((i, r0, a), (i, r0, b), (i + 1, r1, b), (i + 1, r1, a))]
            c.pol(q, mix(escuro, claro, lum))


def boca(c, x, y, r, ang=0., achat=.8, abre=1., fase=0., claro=(214, 146, 86), escuro=(66, 31, 20)):
    """Boca redonda com coroas de dentes, vista quase de frente."""
    ca, sa = math.cos(ang), math.sin(ang)

    def p(a, rr):
        u, v = math.cos(a) * rr * achat, math.sin(a) * rr
        return x + u * ca - v * sa, y + u * sa + v * ca

    def disco(rr, cor):
        c.pol([p(TAU * i / 72, rr) for i in range(72)], cor)
    disco(r * 1.07, escuro)
    for i in range(36):  # lábio com gomos
        a0, a1 = TAU * i / 36, TAU * (i + .8) / 36
        l = .55 + .45 * math.cos(a0 - 3.9 + ang)
        c.pol([p(a0, r * 1.05), p(a1, r * 1.05), p(a1, r * .84), p(a0, r * .84)], mix(escuro, claro, l))
    disco(r * .86 * (.93 + .07 * abre), (30, 12, 11))
    for ro, comp, n, cor in ((.86, .36, 44, (244, 218, 176)), (.66, .28, 36, (205, 150, 98)), (.47, .2, 26, (142, 78, 46))):
        ro *= .93 + .07 * abre
        disco(r * ro, mix((52, 20, 15), (22, 8, 9), (.86 - ro) * 2.4))
        for i in range(n):
            a = TAU * (i + .5 * (n == 36)) / n
            cc = comp * (.86 + .14 * math.sin(i * 2.4 + fase * TAU)) * (1.12 - .22 * abre)
            c.pol([p(a - 2.5 / n, r * ro), p(a + 2.5 / n, r * ro), p(a + .3 / n, r * (ro - cc))], cor)
    disco(r * .2, (14, 5, 7))


def andarilho(c, x, y, h, fase=0., cor=NOITE, lado=1, anda=False, bastao=True, vento=1., olhos=True, luz=None):
    """Figura encapuzada; (x, y) é o chão."""
    s, L = h / 100, lado
    b = abs(math.sin(fase * TAU)) * 2 * s if anda else 0
    pt = lambda a, e: (x + a * s * L, y - e * s - b)
    if anda:
        k = math.sin(fase * TAU) * 15
        for sg in (1, -1):
            c.pol([pt(-5, 36), pt(6, 36), (x + (sg * k + 5) * s * L, y), (x + (sg * k - 4) * s * L, y)], cor)
    else:
        c.pol([pt(-11, 30), pt(-2, 30), pt(-4, 0), pt(-12, 0)], cor)
        c.pol([pt(2, 30), pt(11, 30), pt(12, 0), pt(4, 0)], cor)
    o = [math.sin(fase * TAU * (1 if anda else 1) - k * .9) * (3 + k * 2.2) * vento for k in range(5)]
    capa = [pt(4, 86), pt(-9, 84), pt(-17, 66 + o[0] * .3), pt(-27, 46 + o[1] * .5), pt(-40, 28 + o[2] * .7),
            pt(-52, 14 + o[3]), pt(-38, 13 + o[2]), pt(-26, 7 + o[1] * .5), pt(-12, 10), pt(4, 8), pt(15, 14), pt(16, 50), pt(13, 74)]
    c.pol(capa, cor)
    c.pol([pt(-11, 80), pt(-13, 92), pt(-7, 101), pt(3, 104), pt(11, 98), pt(13, 89), pt(9, 78)], cor)
    if luz:
        c.lin([pt(15, 14), pt(16, 50), pt(13, 74), pt(13, 89), pt(11, 98), pt(3, 104)], luz, max(.6, 1.6 * s))
    if olhos:
        c.circ(*pt(9.5, 91), max(1, 2.1 * s), AZUL)
    if bastao:
        c.lin([pt(23, 0), pt(26, 118)], cor, max(1.2, 2.4 * s))
        c.lin([pt(10, 62), pt(24, 58)], cor, max(1.4, 5 * s))


def libelula(c, x, y, t, cor=NOITE, bat=0., lado=-1):
    """Aeronave de asas batentes, com rastro nas pás."""
    p = lambda a, b: (x + a * t * lado, y + b * t)

    def asa(bx, ang, comp, tinta):
        u, v = math.cos(ang), -math.sin(ang)
        q = lambda k, e: p(bx + u * comp * k - v * e, -.08 + v * comp * k + u * e)
        c.pol([q(0, -.012), q(.35, -.035), q(.8, -.05), q(1, 0), q(.8, .03), q(.35, .025), q(0, .012)], tinta)
    for k, (bx, a0) in enumerate(((.16, 1.02), (.06, 1.5), (-.06, 2.05), (-.16, 2.55))):
        v = math.sin(bat * TAU + k * 1.6)
        asa(bx, a0 + v * .2 - .13, .92, mix(cor, OCRE, .55))
        asa(bx, a0 + v * .2, 1., cor)
    c.pol([p(.56, .03), p(.46, -.07), p(.24, -.13), p(-.18, -.1), p(-.5, -.035), p(-1.05, -.03), p(-1.16, -.13), p(-1.1, .02), p(-.45, .05), p(-.1, .1), p(.24, .12), p(.48, .1)], cor)
    c.pol([p(.49, -.01), p(.42, -.07), p(.26, -.1), p(.29, -.01)], (255, 205, 130))
    for a in (.22, -.04):
        c.lin([p(a, .08), p(a + .05, .2), p(a + .14, .2)], cor, max(1, .025 * t))


def colheitadeira(c, x, y, t, f=0., cor=(38, 19, 15)):
    """Máquina de lagartas com luzes piscando."""
    p = lambda a, b: (x + a * t, y + b * t)
    c.pol([p(-1.05, -.2), p(-.92, -.5), p(-.3, -.56), p(-.18, -.8), p(.42, -.8), p(.55, -.55), p(.95, -.48), p(1.1, -.2)], cor)
    c.pol([p(-.92, -.5), p(-.3, -.56), p(-.18, -.8), p(.42, -.8), p(.4, -.75), p(-.13, -.74), p(-.25, -.5), p(-.9, -.44)], mix(cor, OCRE, .4))
    c.pol([p(-1.05, -.2), p(-1.4, .0), p(-1.2, .02), p(-.8, -.1)], cor)
    for k in range(4):
        cx = -.75 + k * .5
        c.pol([p(cx - .25, -.02), p(cx - .19, -.22), p(cx + .19, -.22), p(cx + .25, -.02), p(cx + .18, .05), p(cx - .18, .05)], mix(cor, NOITE, .6))
        for j in range(5):
            v = ((j / 5 + f * 2) % 1) * .4 - .2
            c.lin([p(cx + v, .05), p(cx + v, .0)], OCRE, .018 * t)
    for k in range(6):
        c.ret(*p(-.7 + k * .26, -.38), *p(-.62 + k * .26, -.33), (255, 208, 120) if (k + int(f * 6)) % 3 else FERRUGEM)
    for k, a in enumerate((-.1, .15, .36)):
        c.lin([p(a, -.8), p(a, -.98 - .05 * k)], cor, .035 * t)
    if int(f * 4) % 2:
        c.circ(*p(.36, -1.1), .03 * t, (255, 96, 60))


def poeira(c, x, y, larg, alt, f, cores, n=16, seed=3):
    """Nuvem de areia em camadas (sombra, corpo e luz) que sobe e cai em ciclo."""
    g = random.Random(seed)
    b = []
    for i in range(int(n * 1.7)):
        v, dx, k, z = (g.random() + f) % 1, g.random() - .5, g.random(), g.random()
        m = math.sin(v * math.pi)
        b.append((x + dx * larg * (.75 + v * .5), y - m * alt * (.25 + k * .75) * (1.15 - abs(dx)), larg ** .75 * .27 * m * (.55 + z * .6)))
    tons = sorted(cores, key=sum)
    for k, (cor, e) in enumerate(zip((tons[0], tons[-1]), (1, .74))):
        for px, py, r in b:
            if r * e > .6: c.circ(px - r * .16 * k, py - r * .2 * k, r * e, cor)


def graos(c, w, h, f, n, cor, seed=5, y0=0, tam=1.6, volta=1):
    """Grãos ao vento; cada um cruza a tela um número inteiro de vezes."""
    g = random.Random(seed)
    for _ in range(n):
        x, y, a, r = g.random(), g.random(), g.random(), g.random()
        px = ((x + f * volta) % 1) * (w + 40) - 20
        py = y0 + y * (h - y0) + math.sin((f + a) * TAU) * 7
        c.lin([(px - 3 - r * 7, py + 1), (px, py)], cor, tam * (.5 + r * .6))


# ---------- letreiro próprio ----------
def letreiro(c, x, y, texto, h, cor, w, esp):
    """Letras geométricas de arcos e hastes; (x, y) é o canto superior esquerdo."""
    m, r = h * .5, h * .5
    for ch in texto:
        L = h * .86
        p = lambda a, b: (x + a * L, y + b * h)
        if ch == "K":
            c.lin([p(0, 0), p(0, 1)], cor, w); c.lin([p(.92, 0), p(.24, .5), p(.92, 1)], cor, w)
        elif ch == "A":
            c.lin([p(0, 1), p(.5, 0), p(1, 1)], cor, w)
        elif ch == "Y":
            c.lin([p(0, 0), p(.5, .5), p(1, 0)], cor, w); c.lin([p(.5, .5), p(.5, 1)], cor, w)
        elif ch in "QO":
            L = h; c.arco(x + r, y + r, r, 0, 361, cor, w)
            if ch == "Q": c.lin([(x + h * .62, y + h * .62), (x + h * 1.02, y + h * 1.02)], cor, w)
        elif ch == "U":
            q = L / 2
            c.lin([p(0, 0), (x, y + h - q)] + [(x + q - q * math.cos(k * math.pi / 30), y + h - q + q * math.sin(k * math.pi / 30)) for k in range(31)] + [p(1, 0)], cor, w)
        elif ch == "E":
            L = h * .8
            c.lin([(x + L, y)] + [(x + r - r * math.sin(k * math.pi / 30), y + r - r * math.cos(k * math.pi / 30)) for k in range(31)] + [(x + L, y + h)], cor, w)
            c.lin([(x + h * .02, y + m), (x + L * .92, y + m)], cor, w)
        elif ch == "L":
            L = h * .62; c.lin([(x, y), (x, y + h), (x + L, y + h)], cor, w)
        elif ch == "T":
            L = h * .8; c.lin([(x, y), (x + L, y)], cor, w); c.lin([(x + L / 2, y), (x + L / 2, y + h)], cor, w)
        elif ch in "BR":
            L = h * .66; q = h * .25
            arco = lambda cy: [(x + L - q, cy - q)] + [(x + L - q + q * math.sin(k * math.pi / 20), cy - q * math.cos(k * math.pi / 20)) for k in range(21)]
            c.lin([(x, y + h), (x, y)] + arco(y + q) + [(x, y + m)], cor, w)
            if ch == "B": c.lin([(x, y + m)] + arco(y + h - q) + [(x, y + h), (x, y + m)], cor, w)
            else: c.lin([(x + L * .45, y + m), (x + L, y + h)], cor, w)
        x += L + esp
    return x - esp


def gravar(nome, fundo, quadro, n, ms, cores=96, frente=None):
    """quadro(c, f) desenha sobre o fundo; f vai de 0 a 1 em laço."""
    w, h = fundo.width // S, fundo.height // S
    qs = []
    for i in range(n):
        im = fundo.copy()
        quadro(Tela(im), i / n)
        if frente: frente(Tela(im))
        qs.append(im.reduce(S))
    k = [0, n // 3, 2 * n // 3]
    am = Image.new("RGB", (w, h * 3))
    for j, i in enumerate(k): am.paste(qs[i], (0, h * j))
    fixas = [AZUL, (28, 98, 176), (8, 26, 60), (236, 250, 255), OSSO, (255, 176, 92), (255, 196, 124), NOITE]
    b = am.quantize(cores - len(fixas), method=Image.Quantize.MEDIANCUT, dither=0).getpalette()[:3 * (cores - len(fixas))]
    pal = Image.new("P", (1, 1))
    tudo = b + [v for q in fixas for v in q]
    pal.putpalette(tudo + tudo[:3] * (256 - len(tudo) // 3))
    fs = [q.quantize(palette=pal, dither=0) for q in qs]
    arq = SAIDA / f"{nome}.gif"
    fs[0].save(arq, save_all=True, append_images=fs[1:], duration=ms, loop=0, optimize=True, disposal=1)
    print(f"{nome}: {w}x{h}, {n} quadros, {arq.stat().st_size // 1024} KB", flush=True)
