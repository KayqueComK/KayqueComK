"""Gera assets/estatisticas.gif com os dados públicos do GitHub (roda todo dia pelo Actions)."""
import collections, json, os, urllib.request
from motor import *

USUARIO = "KayqueComK"
CONSULTA = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount
  nodes{languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()


def buscar():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": CONSULTA, "variables": {"u": USUARIO}}).encode(),
                                 {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "perfil"})
    r = json.load(urllib.request.urlopen(req, timeout=30))
    if r.get("errors"): raise SystemExit(r["errors"])
    return r["data"]["user"]


def main():
    u = buscar()
    cal = u["contributionsCollection"]["contributionCalendar"]
    semanas = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    dias = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    seq = maior = 0
    for d in dias:
        seq = seq + 1 if d else 0
        maior = max(maior, seq)
    ling = collections.Counter()
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]: ling[e["node"]["name"]] += e["size"]
    total = sum(ling.values()) or 1

    W, H = 1200, 560
    X0, X1, BASE, ALT = 56, 1144, 500, 150
    bg = ceu(W, H, (36, 17, 18), (150, 74, 41), (905, 396, 48, (255, 206, 140)), 16)
    bg = duna(bg, [(0, 446), (300, 418), (700, 452), (1200, 424)], (112, 53, 31), (60, 28, 20), [(300, 200)])
    mx = max(semanas) or 1
    n = len(semanas)
    pts = [(X0 + (X1 - X0) * i / (n - 1), BASE - ALT * math.sqrt(v / mx)) for i, v in enumerate(semanas)]
    topo = [(0, BASE)] + pts + [(W, BASE)]
    bg = duna(bg, topo, (222, 134, 72), (98, 45, 27), ondas=False)
    y0 = crista(W, topo)
    Tela(bg).ret(0, BASE + 8, W, H, (28, 14, 13))

    def q(c, f):
        x = X0 + (X1 - X0) * f
        for sg in range(3):  # montículo de areia que percorre a crista
            xx = x - sg * 26
            if X0 < xx < X1:
                y = float(np.interp(xx, np.arange(W * S) / S, y0))
                poeira(c, xx, y + 4, 44 - sg * 8, 26 - sg * 6, (f * 6 + sg * .3) % 1, [(178, 96, 52), (228, 146, 84), (250, 196, 128)], 7, sg + 2)
        libelula(c, 690 + math.sin(f * TAU) * 30, 330 + math.cos(f * TAU) * 8, 44, (30, 14, 14), f * 16)
        graos(c, W, BASE, f, 30, (246, 190, 128), y0=280)

    def t(c):
        c.txt(56, 70, "Atividade no GitHub", 42)
        x = 56
        for v, r in ((cal["totalContributions"], "contribuições em 1 ano"), (maior, "dias na maior sequência"), (u["repositories"]["totalCount"], "repositórios públicos")):
            y = 138 + (x - 56)
            c.txt(56, y, str(v), 46, (255, 196, 124)); c.txt(64 + largura(str(v), 46) + 8, y, r, 28, OSSO, 400)
            x += 60
        for i, (nome, tam) in enumerate(ling.most_common(5)):
            y, pc = 104 + i * 38, tam / total
            c.txt(690, y, nome, 26, OSSO, 400)
            c.ret(850, y - 16, 1050, y - 5, (74, 36, 25)); c.ret(850, y - 16, 850 + max(3, 200 * pc), y - 5, (255, 176, 92))
            c.txt(1144, y, f"{pc * 100:.0f}%" if pc >= .01 else "<1%", 26, (255, 196, 124), 600, "rs")
        ant = None
        for i, w in enumerate(cal["weeks"]):
            m = int(w["contributionDays"][0]["date"][5:7])
            if ant and m != ant and i < n - 1: c.txt(pts[i][0], 542, MESES[m - 1], 22, (232, 186, 136), 400)
            ant = m
    gravar("estatisticas", bg, q, 48, 100, 128, t)


main()
