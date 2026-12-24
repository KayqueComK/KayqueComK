"""Motor dos GIFs do perfil: anima as artes de scripts/artes (Pillow + numpy)."""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).parent
SAIDA = AQUI.parent / "assets"
S = 2  # superamostragem de textos e particulas
TAU = math.tau
OSSO, LARANJA, AMARELO = (250, 234, 206), (255, 158, 20), (250, 178, 2)
TINTA, PRETO, AZUL = (34, 24, 19), (10, 5, 5), (60, 178, 255)


def fonte(tam, peso=600):
    return ImageFont.truetype(str(AQUI / "fonts" / f"saira-{peso}.woff"), int(tam * S))


def largura(s, tam, peso=600):
    return fonte(tam, peso).getlength(s) / S


class Camada:
    """Camada transparente desenhada em S vezes o tamanho."""
    def __init__(self, w, h):
        self.img = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def lin(self, pts, cor, w=1):
        self.d.line([(x * S, y * S) for x, y in pts], fill=cor, width=max(1, round(w * S)), joint="curve")

    def arco(self, x, y, r, a0, a1, cor, w):
        self.lin([(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / 60)),
                   y + r * math.sin(math.radians(a0 + (a1 - a0) * i / 60))) for i in range(61)], cor, w)

    def circ(self, x, y, r, cor):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=cor)

    def ret(self, x0, y0, x1, y1, cor):
        self.d.rectangle([x0 * S, y0 * S, x1 * S - 1, y1 * S - 1], fill=cor)

    def txt(self, x, y, s, tam, cor=OSSO, peso=600, anc="ls"):
        self.d.text((x * S, y * S), s, font=fonte(tam, peso), fill=cor, anchor=anc)

    def pronta(self):
        a = np.asarray(self.img).astype(np.float32)
        h, w = a.shape[0] // S, a.shape[1] // S
        al = a[..., 3:] / 255
        cor = (a[..., :3] * al).reshape(h, S, w, S, 3).mean((1, 3))
        return cor, al.reshape(h, S, w, S, 1).mean((1, 3))


def sobrepor(a, camada, mascara=None):
    cor, al = camada
    if mascara is not None:
        cor, al = cor * mascara[..., None], al * mascara[..., None]
    return a * (1 - al) + cor


def arte(nome, x0, y0, x1, y1, w, h, limpar=False):
    im = Image.open(AQUI / "artes" / f"{nome}.webp").convert("RGB")
    if limpar: im = im.filter(ImageFilter.MedianFilter(3))
    return np.asarray(im.resize((w, h), Image.Resampling.LANCZOS, box=(x0, y0, x1, y1))).astype(np.float32)


def malha(h, w):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return xx, yy


def deformar(a, dx, dy):
    """Reamostra a imagem deslocada (bilinear)."""
    h, w = a.shape[:2]
    xx, yy = malha(h, w)
    x, y = np.clip(xx + dx, 0, w - 1.001), np.clip(yy + dy, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = (x - i)[..., None], (y - j)[..., None]
    return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v


def respirar(a, cx, cy, r, f, forca=.05, achat=1.):
    """Abre e fecha a boca: escala radial que some nas bordas."""
    xx, yy = malha(*a.shape[:2])
    d = np.hypot((xx - cx) / achat, yy - cy) / r
    k = np.clip(1 - d, 0, 1); k = k * k * (3 - 2 * k) * forca * math.sin(f * TAU)
    return deformar(a, (cx - xx) * k, (cy - yy) * k)


def brilho(a, pontos, cor, raio, forca):
    xx, yy = malha(*a.shape[:2])
    g = sum(np.exp(-((xx - x) ** 2 + ((yy - y) * 1.5) ** 2) / (2 * raio ** 2)) for x, y in pontos)
    return a + g[..., None] * np.array(cor, np.float32) * forca


def lum(a):
    return a @ np.array([.299, .587, .114], np.float32)


def vento(c, w, h, f, n, cor, seed=5, dx=1., dy=.1, tam=1.6, comp=9):
    """Areia ao vento em laco perfeito."""
    g = random.Random(seed)
    for _ in range(n):
        x, y, a, r = g.random(), g.random(), g.random(), g.random()
        px = ((x + f * dx) % 1) * (w + 60) - 30
        py = ((y + f * dy * (1 if dy == int(dy) else 0)) % 1) * h + math.sin((f + a) * TAU) * 6
        k = (3 + r * comp) / math.hypot(dx, dy)
        c.lin([(px - dx * k, py - dy * k), (px, py)], cor + (int(90 + 150 * r),), tam * (.5 + r * .7))


def cortina(c, pontos, f, queda, cor, n=40, seed=1):
    """Areia escorrendo a partir de pontos da arte."""
    g = random.Random(seed)
    for _ in range(n):
        (x, y), v, r = g.choice(pontos), (g.random() + f * g.choice((1, 2))) % 1, g.random()
        px, py = x + (g.random() - .5) * 26, y + v * v * queda
        c.lin([(px, py), (px, py + 2 + v * 7)], cor + (int(230 * (1 - v) * (.4 + .6 * r)),), .8 + r)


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


def gravar(nome, quadro, n, ms, texto=None, cores=200, fixas=(), foco=None):
    """quadro(f) devolve a imagem (float); texto vai parado por cima. f vai de 0 a 1 em laco."""
    ruido = np.random.default_rng(1).uniform(-3, 3, (1, 1))
    qs = []
    for i in range(n):
        a = quadro(i / n)
        if ruido.shape[0] == 1:  # granulado fixo: suaviza degrades sem tremer entre quadros
            ruido = np.random.default_rng(1).uniform(-3, 3, a.shape[:2] + (1,)).astype(np.float32)
        a = a + ruido
        if texto: a = sobrepor(a, texto)
        qs.append(Image.fromarray(a.clip(0, 255).astype(np.uint8)))
    w, h = qs[0].size
    am = Image.new("RGB", (w, h * (3 if foco else 2)))
    am.paste(qs[0], (0, 0)); am.paste(qs[n // 2], (0, h))
    if foco:  # amplia a area de destaque para a paleta guardar as cores dela
        for j, i in enumerate((0, n // 4, n // 2, 3 * n // 4)):
            am.paste(qs[i].crop(foco).resize((w // 4, h), Image.Resampling.NEAREST), (j * (w // 4), 2 * h))
    k = cores - len(fixas)
    tudo = am.quantize(k, method=Image.Quantize.MEDIANCUT, dither=0).getpalette()[:3 * k] + [v for q in fixas for v in q]
    pal = Image.new("P", (1, 1)); pal.putpalette(tudo + tudo[:3] * (256 - len(tudo) // 3))
    fs = [q.quantize(palette=pal, dither=0) for q in qs]
    arq = SAIDA / f"{nome}.gif"
    fs[0].save(arq, save_all=True, append_images=fs[1:], duration=ms, loop=0, optimize=True, disposal=1)
    print(f"{nome}: {w}x{h}, {n} quadros, {arq.stat().st_size // 1024} KB", flush=True)
