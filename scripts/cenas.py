"""Gera os GIFs fixos do perfil a partir das artes. Uso: python cenas.py [nome ...]"""
import sys
from motor import *


def borrar(v, n):
    k = np.ones(n) / n
    return np.stack([np.convolve(np.pad(v[:, c], n // 2, mode="edge"), k, "valid")[:len(v)] for c in range(3)], 1)


def esticar_esquerda(a, w, mistura=60):
    """Continua a imagem para a esquerda com a cor da borda dela."""
    h, wa = a.shape[:2]
    x0 = w - wa
    fora = np.repeat(borrar(a[:, :12].mean(1), 25)[:, None], w, 1).astype(np.float32)
    k = np.clip(np.arange(wa) / mistura, 0, 1)[None, :, None]
    fora[:, x0:] = fora[:, x0:] * (1 - k) + a * k
    return fora


def tingir(a):
    """Leva a arte cinza para a escala preto, ferrugem e laranja das outras."""
    v = lum(a)
    pos = (18, 48, 84, 122, 165, 210)
    cor = ((10, 4, 4), (38, 14, 8), (104, 42, 14), (186, 88, 26), (238, 142, 48), (255, 200, 112))
    return np.stack([np.interp(v, pos, [c[i] for c in cor]) for i in range(3)], -1).astype(np.float32)


def mascara_ceu(a):
    """1 onde ha ceu ligado a borda; a criatura e o interior da boca ficam em 0."""
    h, w = a.shape[:2]
    m = Image.fromarray(np.where(lum(a) > 116, 255, 0).astype(np.uint8)).filter(ImageFilter.MedianFilter(5))
    m = m.point(lambda v: 255 if v > 127 else 0)
    for p in ((4, 200), (w - 4, 60), (w - 6, 330), (w // 2, 20)):
        if m.getpixel(p) == 255: ImageDraw.floodfill(m, p, 128)
    m = m.point(lambda v: 255 if v == 128 else 0).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
    return np.asarray(m).astype(np.float32) / 255


def poster(w, h, centro, r):
    """Ceu de poster com o disco, as cores e o papel da arte do andarilho."""
    ref = arte("andarilho", 660, 270, 900, 1110, 240, 840)
    col = borrar(ref.mean(1), 61)
    xx, yy = malha(h, w)
    d = np.hypot(xx - centro[0], yy - centro[1])
    t = np.clip((yy - (centro[1] - r)) / (r * 1.6), 0, 1) * (len(col) - 1)
    disco = col[t.astype(int)] * 1.08
    t = np.clip(yy / h, 0, 1)[..., None]
    fora = np.array((44, 20, 10), np.float32) * (1 - t) + np.array((150, 70, 24), np.float32) * t
    k = np.clip(r - d, 0, 1)[..., None]
    bg = fora * (1 - k) + disco * k
    g = np.random.default_rng(7)  # granulado com a mesma forca do papel da arte
    papel = g.normal(0, 7, (h, w)) + np.asarray(Image.fromarray(g.normal(0, 9, (h // 2 + 1, w // 5 + 1)).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC))
    return (bg + papel[..., None] * .8).astype(np.float32)


def cabecalho():
    W, H, e = 1200, 560, 560 / 1028
    wa = round(1080 * e); x0 = W - wa
    a = arte("criatura", 0, 262, 1080, 1290, wa, H)
    bg = esticar_esquerda(a, W, 50)
    nuv = arte("criatura", 0, 0, 1080, 270, x0 + 60, 430)[:, ::-1]  # nuvens da propria arte
    nuv = nuv - nuv.mean((0, 1))
    k = np.clip((430 - np.arange(430)) / 170, 0, 1)[:, None, None] * np.clip((x0 + 60 - np.arange(x0 + 60)) / 170, 0, 1)[None, :, None]
    bg[:430, :x0 + 60] += nuv * k * .8
    def lado(x1):  # estica a beirada da arte e espelha uma vez
        m = np.asarray(Image.fromarray(a[:, :round(x1 * e)].clip(0, 255).astype(np.uint8)).resize((x0 // 2, H), Image.Resampling.BICUBIC)).astype(np.float32)
        return np.concatenate([m, m[:, ::-1]], 1)[:, :x0]
    t = np.clip((np.arange(H) - 468) / 24, 0, 1)[:, None, None]
    chao = lado(225) * (1 - t) + lado(470) * t
    t = np.clip((np.arange(H) - 372) / 40, 0, 1)[:, None, None]
    bg[:, :x0] = bg[:, :x0] * (1 - t) + chao * t
    t = np.clip((np.arange(H) - 372) / 40, 0, 1)[:, None, None]
    bg[:, x0:] = bg[:, x0:] * (1 - t) + a * t
    P = lambda x, y: (x0 + x * e, (y - 262) * e)
    cx, cy = P(435, 640)
    fundo, ceu = poster(W, H, (cx + 62, 330), 318), mascara_ceu(bg)
    nuvem = np.clip(lum(bg) / 158, .62, 1.16)[..., None]
    chao = np.clip((np.arange(H) - 372) / 60, 0, 1)[:, None]
    ceu = (ceu * (1 - chao))[..., None]
    fundo = fundo * nuvem

    def q(f):
        r = respirar(bg, cx, cy, 215, f, .11)
        r = fundo * ceu + tingir(r) * (1 - ceu)
        c = Camada(W, H)
        cortina(c, [P(*p) for p in ((200, 905), (280, 945), (340, 955), (460, 950), (625, 880), (650, 860), (955, 900))], f, 118, (30, 11, 6), 90)
        r = sobrepor(r, c.pronta())
        c = Camada(W, H); vento(c, W, H, f, 60, (255, 196, 110), dx=1, dy=0, tam=1.3, comp=6)
        return sobrepor(r, c.pronta(), np.clip((np.arange(W) - 600) / 80, 0, 1)[None] * np.clip((np.arange(H) - 330) / 80, 0, 1)[:, None])
    t = Camada(W, H)
    letreiro(t, 60, 118, "KAYQUE", 80, OSSO, 10, 22)
    letreiro(t, 60, 232, "ALBERTO", 45, OSSO, 6, 19)
    t.txt(58, 326, "Desenvolvedor Full Stack", 34, LARANJA)
    gravar("cabecalho", q, 20, 110, t.pronta(), 240, [OSSO, LARANJA], (1090, 30, 1200, 400))


def tremor(h, w, seed, forca):
    g = np.random.default_rng(seed)
    m = lambda: np.asarray(Image.fromarray(g.uniform(-1, 1, (h // 26 + 2, w // 26 + 2)).astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC)) * forca
    return m(), m()


def sobre():
    W, H, e = 1200, 520, .52
    a = arte("guerreiro", 0, 60, 1000, 1060, 520, H, True)
    olhos = [(461 * e, (341 - 60) * e), (527 * e, (328 - 60) * e)]
    versoes = [deformar(a, *tremor(H, 520, s, 1.3)) for s in (1, 2, 3)]
    fundo = np.zeros((H, W, 3), np.float32); fundo[:] = AMARELO
    k = np.clip((520 - np.arange(520)) / 66, 0, 1)[None, :, None]

    def q(f):
        i = round(f * 18)
        r = fundo.copy()
        v = brilho(versoes[(i // 3) % 3], olhos, (10, 100, 255), 4.5, .5 + .4 * math.sin(f * TAU))
        r[:, :520] = r[:, :520] * (1 - k) + v * k
        c = Camada(W, H); vento(c, W, H, f, 44, (150, 74, 0), dx=1, dy=0, tam=1.6)
        return sobrepor(r, c.pronta(), np.repeat(np.clip((500 - np.arange(W)) / 80, 0, 1)[None], H, 0))
    t = Camada(W, H); x = 556
    t.txt(x, 118, "Olá, eu sou o Kayque.", 50, PRETO)
    for i, l in enumerate(("Desenvolvedor full stack autônomo, com foco", "em sistemas web que facilitam o dia a dia", "das pessoas.")):
        t.txt(x, 172 + i * 37, l, 28, PRETO, 400)
    for i, (p, s) in enumerate((("Curso", "Sistemas de Informação, UNIVALE"), ("Local", "Governador Valadares, MG"),
                                ("Estudo", "Estruturas de dados e arquitetura"), ("Meta", "Me tornar analista de dados"))):
        t.txt(x, 316 + i * 45, p, 28, PRETO); t.txt(x + 122, 316 + i * 45, s, 28, PRETO, 400)
    gravar("sobre", q, 18, 110, t.pronta(), 190, [PRETO, AMARELO, AZUL], (205, 125, 290, 180))


def deserto(W, H, x0, y0, esc=1.):
    """Arte do deserto a direita, com a sombra dela continuando para a esquerda."""
    larg = W - x0
    a = arte("deserto", 0, y0, larg / esc, y0 + H / esc, larg, H)
    bg = esticar_esquerda(a, W, 40) if x0 else a
    claro = np.clip((lum(bg) - 55) / 70, 0, 1)
    borda = [(int(np.argmax(claro[y] > .5)), y) for y in range(0, H, 5) if claro[y].max() > .5]
    return bg, claro, borda


def sopro(c, borda, f, n, seed=4, alcance=80):
    """Areia soprada da crista para dentro da sombra."""
    g = random.Random(seed)
    for _ in range(n):
        (x, y), v, r = g.choice(borda), (g.random() + f) % 1, g.random()
        px, py = x - v * alcance * (.4 + r), y - v * 34 * r + 6
        c.lin([(px, py), (px + 5 + 7 * r, py + 2)], (255, 140, 24, int(230 * math.sin(v * math.pi) * (1 - v * .5))), .8 + r)


def experiencia():
    W, H = 1200, 640
    bg, claro, borda = deserto(W, H, 520, 620)

    def q(f):
        c = Camada(W, H); vento(c, W, H, f, 170, (255, 226, 120), dx=-1, dy=-1, tam=1.6, comp=14)
        r = sobrepor(bg, c.pronta(), claro)
        c = Camada(W, H); sopro(c, borda, f, 120)
        return sobrepor(r, c.pronta())
    t = Camada(W, H)
    t.txt(56, 84, "Experiência", 44)
    dados = (("Softek Automação e Tecnologia", "Técnico de suporte em sistemas ERP e SQL Server", "mai 2026 – hoje"),
             ("Livraria João Paulo II", "Vendas consultivas e gestão de clientes em CRM", "set 2025 – mar 2026"),
             ("Drogaria Araujo", "Operação de caixa e sistemas de PDV", "jul – dez 2024"),
             ("Ibi Telecom", "Suporte técnico júnior em redes e internet", "jun – out 2023"))
    for i, (p, s, d) in enumerate(dados):
        y = 154 + i * 124
        t.txt(56, y, p, 32); t.txt(56, y + 34, s, 26, (236, 206, 170), 400); t.txt(56, y + 66, d, 25, LARANJA)
    gravar("experiencia", q, 24, 100, t.pronta(), 180, [OSSO, LARANJA])


def lamina(a, f, x0, y0, x1, y1):
    """Reflexo que percorre a lamina."""
    xx, yy = malha(*a.shape[:2])
    b = np.clip((a.min(2) - 150) / 60, 0, 1) * ((xx > x0) & (xx < x1) & (yy > y0) & (yy < y1))
    p = x0 - 60 + (x1 - x0 + 120) * min(1, f * 1.6)
    g = np.exp(-((xx + (yy - y0) * .4 - p) / 16) ** 2)
    return a * (1 - .1 * b[..., None]) + (b * g * 90)[..., None]


def tecnologias():
    W, H = 1200, 430
    a = arte("guerreiro", 480, 800, 1000, 1247, 500, H, True)
    bg = esticar_esquerda(a, W, 90)
    amar = np.clip((lum(bg) - 110) / 50, 0, 1)

    def q(f):
        r = lamina(bg, f, 1020, 240, 1200, 360)
        c = Camada(W, H); vento(c, W, H, f, 90, (140, 66, 0), dx=1, dy=0, tam=1.8)
        r = sobrepor(r, c.pronta(), amar)
        c = Camada(W, H); vento(c, W, H, f, 16, AMARELO, 9, dx=1, dy=0, tam=1.3)
        return sobrepor(r, c.pronta(), np.repeat(np.clip((np.arange(W) - 660) / 60, 0, 1)[None], H, 0))
    t = Camada(W, H)
    t.txt(56, 78, "Tecnologias", 44)
    for y, p, ls in ((140, "Front-end", ("React, Next.js, TypeScript,", "Tailwind CSS, HTML e CSS")), (240, "Back-end", ("Node.js, APIs REST, C#",)),
                     (302, "Dados", ("SQL Server, MySQL, Supabase",)), (364, "Fluxo", ("Git, GitHub, Figma, Jira",))):
        t.txt(56, y, p, 29, AMARELO)
        for j, l in enumerate(ls): t.txt(214, y + j * 38, l, 29, OSSO, 400)
    gravar("tecnologias", q, 24, 90, t.pronta(), 190, [OSSO, AMARELO], (1010, 250, 1200, 350))


CW, CH, CA = 592, 334, 200


def cartao(nome, titulo, linha, stack, fundo, cor1, cor2, q, n=20, ms=100, foco=None):
    t = Camada(CW, CH)
    t.ret(0, CA, CW, CH, fundo)
    t.txt(26, 242, titulo, 34, cor1); t.txt(26, 276, linha, 23, cor1, 400); t.txt(26, 312, stack, 22, cor2)
    t.lin([(CW - 58, 304), (CW - 34, 304)], cor1, 3); t.lin([(CW - 43, 295), (CW - 33, 304), (CW - 43, 313)], cor1, 3)

    def tela(f):
        r = np.zeros((CH, CW, 3), np.float32); r[:CA] = q(f)
        return r
    gravar("projeto-" + nome, tela, n, ms, t.pronta(), 200, [fundo, cor1, cor2], foco)


SOL, ROCHA, SOMBRA = (AMARELO, PRETO, (112, 40, 0)), ((34, 13, 7), OSSO, (104, 200, 190)), ((22, 3, 2), OSSO, LARANJA)


def p_financely():
    x, y, e = 120, 200, CW / 760
    a = arte("guerreiro", x, y, x + 760, y + CA / e, CW, CA, True)
    olhos = [((461 - x) * e, (341 - y) * e), ((527 - x) * e, (328 - y) * e)]
    vs = [deformar(a, *tremor(CA, CW, s, 1.2)) for s in (1, 2, 3)]
    cartao("financely", "Financely", "Gestão financeira com gráficos e relatórios", "Next.js  /  TypeScript  /  Prisma", *SOL,
           lambda f: brilho(vs[int(f * 18 // 3) % 3], olhos, (10, 100, 255), 6, .5 + .4 * math.sin(f * TAU)), 18, 110, (225, 40, 350, 135))


def p_imobgest():
    x, y, e = 60, 500, CW / 820
    a = tingir(arte("criatura", x, y, x + 820, y + CA / e, CW, CA) * 1.12)
    cartao("imobgest", "ImobGest", "Gestão de imóveis, locações e pagamentos", "React  /  Tailwind CSS  /  Supabase", *ROCHA,
           lambda f: respirar(a, (435 - x) * e, (640 - y) * e, 260, f, .13))


def grao_claro(a, cor, dx, dy, n, lim=70, tam=1.6, comp=12):
    m = np.clip((lum(a) - lim) / 60, 0, 1)

    def q(f):
        c = Camada(CW, CA); vento(c, CW, CA, f, n, cor, dx=dx, dy=dy, tam=tam, comp=comp)
        return sobrepor(a, c.pronta(), m)
    return q


def p_rotinaplus():
    a = arte("deserto", 176, 985, 736, 985 + CA * 560 / CW, CW, CA)
    cartao("rotinaplus", "RotinaPlus", "Rotinas diárias em API, iOS e Android", "Laravel  /  Swift  /  React Native", *SOMBRA, grao_claro(a, (255, 230, 130), -1, -1, 70))


def p_kanban():
    a = arte("guerreiro", 480, 1056, 1000, 1056 + CA * 520 / CW, CW, CA, True)
    g = grao_claro(a, (140, 66, 0), 1, 0, 40, 110)
    cartao("kanban", "Kanban com Pomodoro", "Quadro de tarefas com foco cronometrado", "JavaScript  /  HTML  /  CSS", *SOL,
           lambda f: lamina(g(f), f, 380, 10, 592, 130), foco=(390, 25, 592, 115))


def p_skylofts():
    x, y, e = 77, 452, CW / 760
    a = arte("andarilho", x, y, x + 760, y + CA / e, CW, CA, True) * 1.1
    olhos = [((437 - x) * e, (562 - y) * e), ((486 - x) * e, (562 - y) * e)]

    def q(f):
        r = brilho(a, olhos, (20, 190, 255), 5, .45 + .45 * math.sin(f * TAU))
        c = Camada(CW, CA); vento(c, CW, CA, f, 46, (255, 214, 150), dx=-1, dy=0, tam=1, comp=5)
        return sobrepor(r, c.pronta())
    cartao("skylofts", "Skylofts", "Landing page para locação de chalés", "JavaScript  /  WebGL  /  Figma", *ROCHA, q, foco=(255, 60, 340, 125))


def p_myport():
    a = arte("deserto", 176, 60, 736, 60 + CA * 560 / CW, CW, CA)
    cartao("myport", "MyPort", "Portfólio bilíngue com shaders em tempo real", "Next.js  /  WebGL  /  Framer Motion", *SOMBRA, grao_claro(a, (255, 236, 150), 1, 1, 80))


def botao(nome, texto, y0):
    W, H = 392, 100
    bg, claro, borda = deserto(W, H, 0, y0, W / 736)

    def q(f):
        c = Camada(W, H); vento(c, W, H, f, 26, (255, 232, 130), dx=-1, dy=-1, tam=1.5, seed=y0)
        r = sobrepor(bg, c.pronta(), claro)
        c = Camada(W, H); sopro(c, borda, f, 24, alcance=34)
        return sobrepor(r, c.pronta())
    t = Camada(W, H); t.txt(28, 62, texto, 34)
    gravar(nome, q, 20, 100, t.pronta(), 120, [OSSO])


def rodape():
    W, H = 1200, 190
    y0 = 1128; a = tingir(arte("criatura", 0, y0, 1080, y0 + H * .9, W, H) * 1.05)
    k = np.clip((np.arange(W) - 640) / 420, 0, .74)[None, :, None]
    a = a * (1 - k) + np.array((26, 9, 6), np.float32) * k

    def q(f):
        c = Camada(W, H); vento(c, W, H, f, 100, (255, 196, 110), dx=1, dy=0, tam=.9, comp=5)
        return sobrepor(a, c.pronta())
    t = Camada(W, H); t.txt(1144, 106, "Obrigado pela visita", 38, OSSO, 600, "rs")
    gravar("rodape", q, 24, 90, t.pronta(), 160, [OSSO])


CENAS = {"cabecalho": cabecalho, "sobre": sobre, "experiencia": experiencia, "tecnologias": tecnologias,
         "financely": p_financely, "imobgest": p_imobgest, "rotinaplus": p_rotinaplus, "kanban": p_kanban,
         "skylofts": p_skylofts, "myport": p_myport, "rodape": rodape,
         "botoes": lambda: [botao("contato-portfolio", "Portfólio", 330), botao("contato-linkedin", "LinkedIn", 620), botao("contato-email", "E-mail", 1000)]}

if __name__ == "__main__":
    for nome in sys.argv[1:] or CENAS:
        CENAS[nome]()
