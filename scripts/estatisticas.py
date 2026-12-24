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

    from cenas import deserto, sopro
    W, H = 1200, 580
    bg, claro, borda = deserto(W, H, 850, 0)
    X0, X1, BASE, ALT = 56, 1144, 520, 170
    # a sombra da arte cobre a faixa do grafico
    v = np.clip((np.arange(H) - 210) / 130, 0, 1)[:, None, None]
    bg = bg * (1 - v) + np.array((14, 2, 2), np.float32) * v
    claro = claro * (1 - v[..., 0]); borda = [p for p in borda if p[1] < 260]
    n, mx = len(semanas), max(semanas) or 1
    passo = (X1 - X0) / n

    def q(f):
        c = Camada(W, H); vento(c, W, H, f, 120, (255, 232, 130), dx=1, dy=1, tam=1.6, comp=14)
        r = sobrepor(bg, c.pronta(), claro)
        c = Camada(W, H); sopro(c, borda, f, 40)
        for i, s in enumerate(semanas):  # uma onda de luz percorre as semanas
            alt = 3 + ALT * math.sqrt(s / mx) if s else 3
            d = abs((i / n - f + .5) % 1 - .5) * n
            k = max(0, 1 - d / 5)
            cor = tuple(int(p + (o - p) * k) for p, o in zip((236, 116, 8) if s else (92, 32, 10), (255, 226, 150)))
            c.ret(X0 + i * passo, BASE - alt, X0 + (i + .72) * passo, BASE, cor)
        return sobrepor(r, c.pronta())

    t = Camada(W, H)
    t.txt(56, 84, "Atividade no GitHub", 44)
    for i, (v_, r) in enumerate(((cal["totalContributions"], "contribuições em 1 ano"), (maior, "dias na maior sequência"),
                                 (u["repositories"]["totalCount"], "repositórios públicos"))):
        y = 154 + i * 62
        t.txt(56, y, str(v_), 46, LARANJA); t.txt(72 + largura(str(v_), 46), y, r, 28, OSSO, 400)
    for i, (nome, tam) in enumerate(ling.most_common(5)):
        y, pc = 134 + i * 38, tam / total
        t.txt(580, y, nome, 26, OSSO, 400)
        t.ret(730, y - 15, 890, y - 5, (70, 22, 8)); t.ret(730, y - 15, 730 + max(3, 160 * pc), y - 5, LARANJA)
        t.txt(968, y, f"{pc * 100:.0f}%" if pc >= .01 else "<1%", 26, LARANJA, 600, "rs")
    ant = None
    for i, w in enumerate(cal["weeks"]):
        m = int(w["contributionDays"][0]["date"][5:7])
        if ant and m != ant and i < n - 2: t.txt(X0 + i * passo, 556, MESES[m - 1], 22, (226, 180, 136), 400)
        ant = m
    gravar("estatisticas", q, 27, 100, t.pronta(), 180, [OSSO, LARANJA])


main()
