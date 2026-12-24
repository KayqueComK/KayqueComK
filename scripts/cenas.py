"""Gera os GIFs fixos do perfil. Uso: python cenas.py [nome ...]"""
import sys
from motor import *

QUENTE = dict(topo=(84, 34, 22), base=(236, 158, 88))


def cabecalho():
    W, H = 1200, 500
    bg = ceu(W, H, (70, 28, 20), (238, 160, 90), (850, 232, 158, (255, 222, 164)))
    bg = duna(bg, [(0, 330), (180, 300), (420, 352), (700, 318), (960, 350), (1200, 312)], (214, 128, 68), (150, 74, 38), [(180, 190), (700, 200)])
    bg = duna(bg, [(0, 392), (260, 362), (560, 404), (860, 378), (1200, 398)], (196, 106, 52), (104, 47, 26), [(260, 240)], seed=3)
    frente = duna(Image.new("RGB", bg.size, (255, 0, 255)), [(0, 440), (200, 414), (520, 462), (900, 432), (1200, 452)], (108, 50, 28), (34, 16, 13), [(200, 260), (900, 260)], seed=6)
    a = np.asarray(frente); mask = Image.fromarray(((a != (255, 0, 255)).any(2) * 255).astype(np.uint8))

    def q(c, f):
        libelula(c, 1290 - f * 1380, 42 + math.sin(f * TAU) * 3, 34, (44, 19, 16), f * 12)
        s = math.sin(f * TAU)
        def cam(u):
            a = u * 2.35  # arco amplo: reta curta e depois giro constante
            x = 902 + 172 * math.cos(a) + s * 12 * u * u
            return x, 480 - 125 * (1 - (1 - min(1, u * 1.7)) ** 2) - 172 * math.sin(a) + math.cos(f * TAU) * 5 * u
        verme(c, cam, lambda u: 86 - 14 * u, fase=0, aneis=30, luz=1)
        x, y = cam(1); x0, y0 = cam(.95)
        boca(c, x, y, 78, math.atan2(y - y0, x - x0), .74, .5 + .5 * math.sin(f * TAU), f)
        g = random.Random(8)
        for i in range(46):  # areia escorrendo do corpo
            u, l, v = .25 + g.random() * .7, g.random() * 2 - 1, (g.random() + f * 2) % 1
            px, py = cam(u)
            c.lin([(px + l * 84, py + 30 + v * 190), (px + l * 84, py + 38 + v * 190 + v * 9)], (240, 190, 124), 1.8)
        poeira(c, 1075, 440, 300, 78, f, [(222, 142, 82), (196, 112, 60), (240, 176, 108)], 30)
        poeira(c, 1075, 462, 380, 46, (f + .5) % 1, [(168, 88, 46), (206, 124, 68)], 26, 9)
        c.img.paste(frente, (0, 0), mask)
        for i, (px, hh) in enumerate(((118, 86), (196, 98), (268, 80))):
            andarilho(c, px, 432 + i * 3, hh, f * 2 + i * .23, bastao=i == 1, luz=(214, 122, 62))
        graos(c, W, H, f, 34, (250, 206, 142), y0=250)

    def t(c):
        letreiro(c, 62, 66, "KAYQUE", 78, OSSO, 9, 26)
        letreiro(c, 62, 180, "ALBERTO", 44, OSSO, 5, 21)
        c.txt(60, 272, "Desenvolvedor Full Stack", 34, (255, 226, 176))
    gravar("cabecalho", bg, q, 44, 90, 176, t)


def retrato(c, f):
    """Rosto encapuzado com olhos azuis que piscam."""
    v = math.sin(f * TAU)
    P = lambda *p: [(x + 215, y) for x, y in p]
    c.pol(P((-190, 420), (-172, 330), (-120, 268), (-112, 150), (-78, 66), (0, 28), (78, 66), (112, 150), (120, 268), (172, 330), (190, 420)), (74, 35, 22))
    c.pol(P((0, 28), (78, 66), (112, 150), (120, 268), (172, 330), (190, 420), (90, 420), (96, 290), (84, 160), (50, 86)), (150, 78, 42))
    c.pol(P((-112, 150), (-78, 66), (0, 28), (-46, 84), (-82, 160), (-90, 290), (-120, 268)), (52, 24, 17))
    c.pol(P((-82, 170), (-52, 90), (0, 62), (52, 90), (82, 170), (84, 268), (48, 340), (0, 362), (-48, 340), (-84, 268)), (28, 13, 12))
    c.pol(P((-64, 160), (-36, 116), (36, 116), (64, 160), (66, 224), (-66, 224)), (166, 98, 60))
    c.pol(P((8, 116), (36, 116), (64, 160), (66, 224), (14, 224)), (206, 134, 84))
    c.pol(P((-64, 160), (-36, 116), (36, 116), (64, 160), (50, 142), (0, 134), (-50, 142)), (84, 42, 27))
    pisca = 1 if .46 < f < .5 or .56 < f < .6 else 0
    for sg in (-1, 1):
        c.pol(P((sg * 56, 158), (sg * 14, 168), (sg * 12, 176), (sg * 56, 168)), (40, 18, 14))
        if pisca:
            c.lin(P((sg * 50, 188), (sg * 32, 192), (sg * 14, 188)), (60, 28, 19), 4)
        else:
            c.pol(P((sg * 53, 185), (sg * 40, 176), (sg * 24, 176), (sg * 12, 188), (sg * 26, 196), (sg * 42, 195)), (28, 98, 176))
            c.circ(215 + sg * 31 + v * 3, 186, 9.4, AZUL); c.circ(215 + sg * 31 + v * 3, 186, 4.2, (8, 26, 60))
            c.circ(215 + sg * 31 + 3 + v * 3, 183, 2, (236, 250, 255))
    c.pol(P((-8, 186), (8, 186), (15, 226), (-15, 226)), (188, 116, 72))
    c.pol(P((-70, 214), (-20, 222), (0, 212), (20, 222), (70, 214), (66, 284), (38, 332), (0, 346), (-38, 332), (-66, 284)), (54, 30, 24))
    c.pol(P((6, 214), (20, 222), (70, 214), (66, 284), (38, 332), (6, 344)), (82, 47, 34))
    for y in (246, 272, 298):
        c.lin(P((-62 + (y - 246) * .3, y), (0, y + 12), (62 - (y - 246) * .3, y)), (32, 17, 15), 3)
    c.lin(P((9, 219), (30, 230), (58, 226), (78, 246), (84, 300), (70, 372)), (24, 13, 12), 8)
    c.lin(P((9, 218), (30, 228), (58, 224), (77, 244), (82, 300), (69, 372)), (150, 96, 62), 3)
    c.pol(P((-150, 420), (-96, 352), (-40, 372 + v * 3), (0, 384), (40, 372 - v * 3), (96, 352), (150, 420)), (102, 50, 30))
    for k in (-1, 0, 1):
        c.lin(P((k * 40, 384), (k * 62 + v * 3, 420)), (62, 29, 20), 4)


def sobre():
    W, H = 1200, 420
    bg = ceu(W, H, (30, 15, 17), (104, 48, 30), (345, 104, 50, (244, 208, 158)), 12)
    Tela(bg).circ(436, 58, 17, (214, 156, 112))
    bg = duna(bg, [(0, 330), (330, 292), (640, 344), (960, 306), (1200, 338)], (82, 39, 26), (36, 18, 16), [(330, 220), (960, 180)])

    def q(c, f):
        graos(c, W, H, f, 40, (206, 130, 78), y0=40)
        retrato(c, f)

    def t(c):
        x = 490
        c.txt(x, 92, "Olá, eu sou o Kayque.", 48)
        for i, l in enumerate(("Desenvolvedor full stack autônomo, com foco em",
                               "sistemas web que facilitam o dia a dia das pessoas.")):
            c.txt(x, 142 + i * 36, l, 27, (246, 214, 170), 400)
        for i, (a, b) in enumerate((("Curso", "Sistemas de Informação, UNIVALE"),
                                    ("Local", "Governador Valadares, MG"),
                                    ("Estudo", "Estruturas de dados e arquitetura"),
                                    ("Meta", "Me tornar analista de dados"))):
            y = 244 + i * 43
            c.txt(x, y, a, 27, (255, 176, 92)); c.txt(x + 118, y, b, 27, OSSO, 400)
    gravar("sobre", bg, q, 40, 100, 160, t)


def experiencia():
    W, H = 1200, 600
    bg = ceu(W, H, (56, 24, 20), (226, 142, 78), (740, 404, 66, (255, 206, 140)), 16)
    bg = escurecer(bg, 0, 0, 1200, 600, (30, 14, 14), .86, .3, True)
    bg = duna(bg, [(0, 420), (300, 392), (640, 436), (900, 404), (1200, 430)], (178, 94, 48), (92, 42, 25), [(300, 200), (900, 160)])
    fr = duna(Image.new("RGB", bg.size, (255, 0, 255)), [(0, 572), (300, 556), (700, 578), (1200, 560)], (92, 42, 25), (40, 19, 15), seed=4)
    mask = Image.fromarray(((np.asarray(fr) != (255, 0, 255)).any(2) * 255).astype(np.uint8))

    def q(c, f):
        def cam(u):
            x = 1300 - 1400 * u
            return x, 540 + math.sin(u * TAU * 1.5 + f * TAU) * 13
        verme(c, cam, lambda u: 68, fase=-f * 4, aneis=46, luz=1)
        for i, px in enumerate((650, 742, 820)):
            u = (1300 - px) / 1400
            y = cam(u)[1] - 65
            c.lin([(px - 14, y - 26), (px - 48, y + 12)], (30, 14, 12), 3)
            andarilho(c, px, y + 2, 82 - i * 5, f * 2 + i * .3, lado=-1, bastao=False, vento=1.5, luz=(236, 150, 84))
        for k, px in enumerate(range(20, 1240, 120)):
            poeira(c, px, 572, 150, 34, (f * 2 + k * .37) % 1, [(196, 112, 60), (224, 146, 86), (150, 76, 40)], 9, k)
        c.img.paste(fr, (0, 0), mask)
        graos(c, W, H, f, 40, (250, 200, 138), y0=390, volta=1)

    def t(c):
        c.txt(56, 66, "Experiência", 42)
        dados = (("Softek Automação e Tecnologia", "Técnico de suporte em sistemas ERP e SQL Server", "mai 2026 – hoje"),
                 ("Livraria João Paulo II", "Vendas consultivas e gestão de clientes em CRM", "set 2025 – mar 2026"),
                 ("Drogaria Araujo", "Operação de caixa e sistemas de PDV", "jul – dez 2024"),
                 ("Ibi Telecom", "Suporte técnico júnior em redes e internet", "jun – out 2023"))
        c.lin([(66, 112), (66, 112 + 78 * 3)], (196, 112, 60), 3)
        for i, (a, b, d) in enumerate(dados):
            y = 120 + i * 78
            c.circ(66, y - 9, 10, (30, 14, 14)); c.circ(66, y - 9, 7, (255, 176, 92) if i else AZUL)
            c.txt(98, y, a, 31); c.txt(98, y + 32, b, 25, (244, 208, 162), 400)
            c.txt(1144, y, d, 26, (255, 196, 124) if i else OSSO, 600, "rs")
    gravar("experiencia", bg, q, 32, 90, 160, t)


def tecnologias():
    W, H = 1200, 430
    bg = ceu(W, H, (88, 36, 22), (240, 164, 92), (1000, 150, 74, (255, 224, 166)), 14)
    bg = duna(bg, [(0, 286), (320, 262), (720, 306), (1010, 272), (1200, 290)], (206, 118, 60), (120, 56, 30), [(320, 190), (1010, 160)])
    bg = duna(bg, [(0, 356), (460, 336), (800, 366), (1200, 344)], (158, 78, 40), (54, 25, 18), [(460, 200)], seed=5)
    claro, foco = bg, Image.new('L', bg.size, 0)  # luz do sol recorta a sombra em diagonal
    ImageDraw.Draw(foco).polygon([(860 * S, 0), (W * S, 0), (W * S, H * S), (690 * S, H * S)], fill=255)
    bg = escurecer(bg, 0, 0, W, H, (32, 15, 14), .62, .62)
    bg = Image.composite(claro, bg, foco)

    def q(c, f):
        poeira(c, 1140, 318, 190, 90, f, [(224, 142, 80), (202, 116, 62), (240, 176, 108)], 26, 2)
        colheitadeira(c, 985, 352 + math.sin(f * TAU * 4) * 1.2, 118, f)
        poeira(c, 850, 366, 170, 44, (f * 2) % 1, [(255, 160, 62), (236, 128, 44), (255, 196, 110)], 22, 7)
        libelula(c, 1010 + math.sin(f * TAU) * 24, 96 + math.cos(f * TAU) * 9, 72, (48, 21, 17), f * 12)
        g = random.Random(4)
        for i in range(60):
            x, y, a = g.random() * W, 250 + g.random() * 180, g.random()
            if math.sin((f + a) * TAU) > .35: c.circ(x, y, 1.7, (255, 186, 92))
        graos(c, W, H, f, 26, (250, 200, 134), y0=230)

    def t(c):
        c.txt(56, 74, "Tecnologias", 42)
        for i, (a, b) in enumerate((("Front-end", ("React, Next.js, TypeScript,", "Tailwind CSS, HTML e CSS")),
                                    ("Back-end", ("Node.js, APIs REST, C#",)),
                                    ("Dados", ("SQL Server, MySQL, Supabase",)),
                                    ("Fluxo", ("Git, GitHub, Figma, Jira",)))):
            y = 132 + (0, 104, 164, 224)[i]
            c.txt(56, y, a, 28, (255, 176, 92))
            for j, l in enumerate(b): c.txt(214, y + j * 37, l, 29, OSSO, 400)
    gravar("tecnologias", bg, q, 36, 90, 160, t)


# ---------- cartões de projeto ----------
CW, CH = 592, 330


def veu(bg):
    bg = escurecer(bg, 0, 150, CW, 206, (28, 13, 13), 0, .93, True)
    return escurecer(bg, 0, 206, CW, CH, (28, 13, 13), .94, .94)


def cartao(nome, titulo, linhas, stack, bg, q, n=32, ms=90):
    bg = veu(bg)

    def t(c):
        c.txt(28, 222, titulo, 34)
        c.txt(28, 258, linhas, 23, (246, 214, 170), 400)
        c.txt(28, 298, stack, 22, (255, 176, 92))
        c.lin([(CW - 58, 298), (CW - 34, 298)], OSSO, 3); c.lin([(CW - 43, 289), (CW - 33, 298), (CW - 43, 307)], OSSO, 3)
    gravar(nome, bg, q, n, ms, 128, t)


def base(sol, dunas, topo=(84, 34, 22), fim=(238, 160, 90), corsol=(255, 222, 164)):
    bg = ceu(CW, CH, topo, fim, (*sol, corsol), 16)
    for i, (p, k) in enumerate(dunas):
        bg = duna(bg, p, [(208, 120, 62), (164, 82, 42)][i % 2], [(130, 62, 33), (70, 32, 21)][i % 2], k, seed=i + 2)
    return bg


def p_financely():
    bg = base((440, 80, 44), [([(0, 140), (200, 118), (420, 146), (592, 126)], [(200, 110)]), ([(0, 176), (300, 166), (592, 178)], [])])
    def q(c, f):
        poeira(c, 372, 166, 110, 60, f, [(228, 146, 84), (206, 120, 64), (242, 180, 112)], 20, 2)
        colheitadeira(c, 250, 178 + math.sin(f * TAU * 4), 84, f)
        poeira(c, 142, 184, 110, 34, (f * 2) % 1, [(255, 160, 62), (255, 196, 110), (236, 128, 44)], 18, 7)
        graos(c, CW, 190, f, 14, (252, 208, 146), y0=60)
    cartao("projeto-financely", "Financely", "Gestão financeira com gráficos e relatórios", "Next.js  /  TypeScript  /  Prisma", bg, q)


def p_imobgest():
    bg = base((120, 70, 36), [([(0, 150), (180, 134), (420, 156), (592, 140)], [])], topo=(46, 21, 22), fim=(206, 116, 62), corsol=(250, 206, 150))
    c = Tela(bg); g = random.Random(12); jan = []
    for x, w, h, cor in ((210, 90, 74, (118, 56, 33)), (450, 110, 82, (118, 56, 33)), (270, 110, 118, (92, 42, 27)), (372, 96, 146, (76, 34, 23)), (330, 60, 84, (58, 26, 19)), (440, 84, 66, (58, 26, 19)), (526, 80, 100, (92, 42, 27))):
        c.pol([(x - 9, 200), (x + 5, 190 - h), (x + w * .3, 182 - h), (x + w * .72, 182 - h), (x + w - 5, 190 - h), (x + w + 9, 200)], cor)
        c.pol([(x + w * .3, 182 - h), (x + 5, 190 - h), (x - 9, 200), (x + 7, 200), (x + 17, 192 - h)], mix(cor, OCRE, .4))
        for yy in range(int(202 - h), 176, 17):
            for xx in range(x + 22, x + w - 12, 16):
                if g.random() < .5: jan.append((xx, yy, g.random()))
    bg = duna(bg, [(0, 176), (260, 188), (592, 174)], (150, 74, 39), (70, 32, 21))
    def q(c, f):
        for x, y, a in jan:
            if y < 172: c.ret(x, y, x + 5, y + 8, (255, 204, 116) if math.sin((f + a) * TAU) > -.35 else (120, 60, 34))
        libelula(c, 640 - ((f + .3) % 1) * 720, 36 + math.sin(f * TAU) * 5, 34, (36, 16, 15), f * 10)
        graos(c, CW, 200, f, 14, (246, 190, 128), y0=100)
    cartao("projeto-imobgest", "ImobGest", "Gestão de imóveis, locações e pagamentos", "React  /  Tailwind CSS  /  Supabase", bg, q)


def p_rotinaplus():
    bg = ceu(CW, CH, (62, 27, 24), (232, 148, 82), None, 16)
    bg = duna(bg, [(0, 150), (150, 128), (360, 156), (592, 132)], (190, 104, 54), (124, 58, 32), [(150, 100)])
    fr = duna(bg, [(0, 178), (300, 170), (592, 180)], (120, 56, 32), (60, 28, 20), seed=4)
    fr = veu(fr)
    a = np.asarray(bg); mk = Image.fromarray(((yy_mask(CW, CH, [(0, 150), (150, 128), (360, 156), (592, 132)])) * 255).astype(np.uint8))
    def q(c, f):
        for k, (r, cor) in enumerate(((34, (255, 220, 160)), (22, (222, 190, 172)))):
            a = math.pi + (f + k * .5) % 1 * TAU
            x, y = 296 + math.cos(a) * 250, 168 + math.sin(a) * 124
            c.circ(x, y, r * 1.35, mix(cor, (190, 104, 60), .72)); c.circ(x, y, r, cor)
        c.img.paste(fr, (0, 0), mk)
        for i in range(4):
            andarilho(c, 180 + i * 78, 177 - (i in (1, 2)) * 2, 66 - (i % 2) * 7, f * 4 + i * .25, anda=True, bastao=i == 3, luz=(224, 134, 74))
        graos(c, CW, 200, f, 16, (250, 200, 138), y0=90)
    cartao("projeto-rotinaplus", "RotinaPlus", "Rotinas diárias em API, iOS e Android", "Laravel  /  Swift  /  React Native", bg, q, 40)


def yy_mask(w, h, pontos):
    y0 = crista(w, pontos)
    return (np.arange(h * S)[:, None] / S) >= y0[None, :]


def p_kanban():
    bg = base((150, 84, 50), [([(0, 136), (300, 116), (592, 142)], [(300, 120)]), ([(0, 172), (330, 160), (592, 176)], [])])
    def q(c, f):
        k = (f * 2) % 1
        bat = max(0, 1 - k * 5) if k < .2 else min(1, (k - .2) / .8) * 0
        alto = 26 * (min(1, k / .75) if k < .75 else (1 - (k - .75) / .25) ** 2)
        for j in range(3):  # ondas no chão
            r = ((k + j / 3) % 1)
            rr = 30 + r * 190
            for w_, cor in ((3, mix((255, 206, 140), (120, 58, 32), r)),):
                c.lin([(360 + math.cos(TAU * i / 60) * rr, 178 + math.sin(TAU * i / 60) * rr * .075) for i in range(61)], cor, w_)
        for dx in (-26, 26): c.lin([(360, 126), (360 + dx, 184)], NOITE, 5)
        c.lin([(360, 60), (360, 186)], NOITE, 8)
        c.ret(348, 58, 372, 66, NOITE)
        c.pol([(340, 74 - alto + 26), (380, 74 - alto + 26), (376, 108 - alto + 26), (344, 108 - alto + 26)], (48, 22, 17))
        c.ret(344, 80 - alto + 26, 376, 85 - alto + 26, (255, 170, 84))
        if k > .92 or k < .1: poeira(c, 360, 184, 90, 22, .4, [(240, 176, 108), (212, 130, 72)], 12, 3)
        andarilho(c, 470, 178, 84, f * 2, lado=-1, bastao=False, luz=(226, 138, 78))
        graos(c, CW, 200, f, 14, (252, 208, 146), y0=70)
    cartao("projeto-kanban", "Kanban com Pomodoro", "Quadro de tarefas com foco cronometrado", "JavaScript  /  HTML  /  CSS", bg, q)


def p_skylofts():
    bg = base((300, 88, 62), [([(0, 158), (140, 136), (400, 162), (592, 142)], [(140, 100)]), ([(0, 184), (300, 174), (592, 186)], [])], topo=(104, 44, 26), fim=(246, 178, 106))
    def q(c, f):
        s = math.sin(f * TAU)
        libelula(c, 316 + s * 10, 122 + math.cos(f * TAU) * 5, 98, (40, 18, 16), f * 12)
        libelula(c, 500 + s * 6, 46 - s * 4, 40, (96, 44, 28), f * 12 + .3)
        libelula(c, 88 - s * 5, 56 + s * 4, 30, (112, 52, 32), f * 12 + .6)
        poeira(c, 320, 182, 280, 26, f, [(236, 166, 98), (206, 124, 68)], 22, 5)
        graos(c, CW, 200, f, 18, (255, 218, 156), y0=70, volta=2)
    cartao("projeto-skylofts", "Skylofts", "Landing page para locação de chalés", "JavaScript  /  WebGL  /  Figma", bg, q)


def p_portfolio():
    bg = base((296, 96, 128), [([(0, 156), (160, 138), (420, 160), (592, 144)], [])], topo=(60, 26, 21), fim=(222, 138, 76), corsol=(246, 184, 112))
    fr = duna(bg, [(0, 172), (180, 180), (400, 178), (592, 170)], (148, 72, 38), (70, 32, 21), seed=5)
    fr = veu(fr)
    mk = Image.fromarray((yy_mask(CW, CH, [(0, 172), (180, 180), (400, 178), (592, 170)]) * 255).astype(np.uint8))
    def q(c, f):
        s = math.sin(f * TAU)
        verme(c, lambda u: (296 + s * 5 * u, 260 - 150 * u), lambda u: 92 - 4 * u, aneis=9, luz=1)
        boca(c, 296 + s * 5, 100 + math.cos(f * TAU) * 3, 88, 0, 1, .5 + .5 * s, f)
        poeira(c, 296, 182, 330, 46, f, [(222, 142, 82), (190, 106, 56), (240, 176, 108)], 32, 4)
        c.img.paste(fr, (0, 0), mk)
        for i, x in enumerate((78, 118)): andarilho(c, x, 182, 58 - i * 6, f + i * .3, bastao=not i, luz=(220, 130, 72))
        graos(c, CW, 200, f, 16, (250, 200, 138), y0=60)
    cartao("projeto-myport", "MyPort", "Portfólio bilíngue com shaders em tempo real", "Next.js  /  WebGL  /  Framer Motion", bg, q)


# ---------- botões e rodapé ----------
def botao(nome, texto, seed):
    W, H = 392, 100
    bg = ceu(W, H, (54, 25, 20), (120, 56, 32), (334, 44, 24, (255, 224, 168)), 8)
    bg = duna(bg, [(0, 74), (120, 62), (260, 80), (392, 66)], (104, 49, 29), (62, 29, 21), [], seed=seed)
    def q(c, f):
        def cam(u): return 372 - 78 * u, 88 - math.sin(u * math.pi) * 34 + math.sin(f * TAU + u * 3) * 3
        verme(c, cam, lambda u: 11 - 2 * u, fase=-f * 4, aneis=12)
        poeira(c, 372, 90, 40, 14, f, [(226, 146, 84), (196, 112, 60)], 8, seed)
        poeira(c, 294, 90, 40, 14, (f + .5) % 1, [(226, 146, 84), (196, 112, 60)], 8, seed + 1)
        graos(c, W, H, f, 8, (252, 206, 142), seed)
    gravar(nome, bg, q, 24, 100, 80, lambda c: c.txt(30, 62, texto, 34))


def rodape():
    W, H = 1200, 170
    bg = ceu(W, H, (56, 24, 21), (214, 126, 68), (930, 92, 48, (255, 216, 154)), 9)
    P = [(0, 128), (280, 112), (620, 134), (930, 116), (1200, 128)]
    bg = duna(bg, P, (116, 54, 31), (40, 19, 15), [(280, 120)])
    y0 = crista(W, P)
    def q(c, f):
        for i in range(9):  # caravana em laço
            x = ((i / 9 + f / 9) % 1) * 1300 - 50
            y = float(np.interp(x, np.arange(W * S) / S, y0)) + 3
            andarilho(c, x, y, 54, f * 3, anda=True, bastao=False, luz=(214, 124, 66))
        graos(c, W, H, f, 30, (246, 190, 128), y0=70)
    def t(c): c.txt(600, 50, "Obrigado pela visita", 32, OSSO, 600, "ms")
    gravar("rodape", bg, q, 32, 90, 72, t)


CENAS = {"cabecalho": cabecalho, "sobre": sobre, "experiencia": experiencia, "tecnologias": tecnologias,
         "financely": p_financely, "imobgest": p_imobgest, "rotinaplus": p_rotinaplus, "kanban": p_kanban,
         "skylofts": p_skylofts, "portfolio": p_portfolio, "rodape": rodape,
         "botoes": lambda: [botao("contato-portfolio", "Portfólio", 2), botao("contato-linkedin", "LinkedIn", 5), botao("contato-email", "E-mail", 8)]}

if __name__ == "__main__":
    for nome in sys.argv[1:] or CENAS:
        CENAS[nome]()
