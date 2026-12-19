#!/usr/bin/env python3
"""Génère les notes trimestrielles PDF du Baromètre du risque narratif (page de garde + corps)."""
import json, io, os, asyncio, subprocess
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pypdf import PdfWriter, PdfReader

ROOT = "/home/claude/impact-on.github.io"
OUT = os.path.join(ROOT, "risque-narratif", "publications")
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(ROOT, "data", "irnp_scan.json")))
QS = {q["q"]: q for q in D["quarters"]}
ORDER = [q["q"] for q in D["quarters"]]
G9, G8, G6, G4, G3 = "#0A3A2A", "#0F4D3A", "#1B7A58", "#4FB58A", "#8FDDB8"
OR, AQ, INK, MUT, LN = "#f47230", "#00a383", "#1E2723", "#5E6964", "#D6DDD9"
LV = [(20, "Faible", "#0aac23"), (40, "Modéré", "#fbb315"), (60, "Élevé", "#f18a59"), (80, "Très élevé", "#dc3c3d"), (101, "Critique", "#8f1d1e")]
CN = [("T", "Tonalité médiatique"), ("C", "Concentration sur le risque"), ("I", "Crédibilité institutionnelle"),
      ("E", "Exposition médias investisseurs"), ("M", "Réaction de marché"), ("O", "Récit d'opportunité")]
EX = [['Hydrocarbures & gaz',5,[5,1,1,3,5,2]],['Mines',4,[5,1,1,2,4,2]],['Banques & assurances',4,[3,3,5,2,2,2]],['BTP & infrastructures',3,[3,5,2,1,4,4]],['Énergie & électricité',3,[4,4,3,1,5,3]],['Tourisme & hôtellerie',3,[3,1,1,5,3,4]],['Transport & port',3,[4,3,1,3,4,2]],['Télécoms & numérique',2,[3,1,1,1,3,1]],['Agro-industrie & export',2,[3,1,1,4,2,3]],['Pêche',2,[2,1,0,4,1,5]],['Immobilier',2,[3,2,2,2,4,3]],['Industrie manufacturière',1,[2,2,1,2,3,3]],['Commerce & distribution',1,[1,2,1,1,1,3]],['Agriculture vivrière',0,[0,3,0,0,1,5]]]
CW = [.25, .2, .2, .15, .1, .1]
closed = [q["IRNP"] for q in D["quarters"] if not q["partial"]]
CALM = sum(sorted(closed)[:4]) / 4
V = lambda c: 100 * sum(w * x / 5 for w, x in zip(CW, c))
thr = lambda m, ir: ir * (0.5 + 0.5 * m / 5)
vc = lambda v: 0 if v < 35 else 1 if v < 55 else 2
tc = lambda t: 0 if t < 40 else 1 if t < 65 else 2
MX = [["Faible", "Intermédiaire", "Fort"], ["Faible", "Intermédiaire", "Critique"], ["Intermédiaire", "Fort", "Critique"]]
CLC = {"Faible": "#0aac23", "Intermédiaire": "#fbb315", "Fort": "#f18a59", "Critique": "#dc3c3d"}
imp = lambda m, c, ir: -0.35 * V(c) / 100 * (thr(m, ir) - thr(m, CALM)) / 10
lev = lambda x: next(l for l in LV if x < l[0])
sg = lambda x: ("+" if x > 0 else "") + fr(x)
fr = lambda x, d=1: f"{x:.{d}f}".replace(".", ",").replace("-", "−")

CACHE = os.path.join(ROOT, "data", "cache")
def _series(k):
    out = {}
    for f in sorted(x for x in os.listdir(CACHE) if x.startswith(f"hist_{k}_")) + [f"rec_{k}.json"]:
        js = json.load(open(os.path.join(CACHE, f)))["data"]
        for p in js.get("timeline", [{}])[0].get("data", []):
            out[p["date"][:8]] = float(p.get("value") or 0)
    return out
RAW = {k: _series(k) for k in ["eco", "risk", "cred", "mkt", "opp", "inv"]}
TONE = _series("tone")
qk = lambda d: f"{d[:4]}T{(int(d[4:6]) - 1) // 3 + 1}"
def qsum(k, q): return sum(v for d, v in RAW[k].items() if qk(d) == q)
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
def months(q):
    m0 = 3 * (int(q[-1]) - 1) + 1
    return [(MOIS[m - 1], int(sum(v for d, v in RAW["eco"].items() if d[:4] == q[:4] and int(d[4:6]) == m))) for m in range(m0, m0 + 3)]
def ar1(q):
    hist = [x["IRNP"] for x in D["quarters"] if not x["partial"] and x["q"] <= q]
    x, y = hist[:-1], hist[1:]
    mx, my = sum(x) / len(x), sum(y) / len(y)
    phi = max(0, min(.95, sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)))
    res = [b - (my + phi * (a - mx)) for a, b in zip(x, y)]
    sig = (sum(r * r for r in res) / max(len(res) - 2, 1)) ** .5
    mu = (my - phi * mx) / (1 - phi) if phi < 1 else my
    last = hist[-1]; out = []; qq = q
    for h in range(1, 5):
        y_, t = int(qq[:4]), int(qq[-1]) + 1
        if t > 4: y_, t = y_ + 1, 1
        qq = f"{y_}T{t}"
        v = mu + phi ** h * (last - mu)
        sd = sig * ((1 - phi ** (2 * h)) / (1 - phi * phi)) ** .5
        out.append((qq, v, max(0, v - 1.28 * sd), min(100, v + 1.28 * sd), max(0, v - 1.96 * sd), min(100, v + 1.96 * sd)))
    return phi, sig, mu, out

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 10, "svg.fonttype": "none", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": LN, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT})


def svg(fig):
    b = io.StringIO()
    fig.savefig(b, format="svg", bbox_inches="tight", transparent=True)
    plt.close(fig)
    s = b.getvalue()
    return s[s.index("<svg"):]


def chart_irnp(q):
    ORDER = [k for k in globals()["ORDER"] if k <= q]
    fig, ax = plt.subplots(figsize=(7.2, 2.9))
    xs = list(range(len(ORDER)))
    lo = 0
    for t, _, c in LV:
        ax.axhspan(lo, min(t, 100), color=c, alpha=.07, lw=0); lo = min(t, 100)
    ir = [QS[k]["IRNP"] for k in ORDER]
    op = [QS[k]["O"] for k in ORDER]
    ax.plot(xs, op, color=AQ, lw=1.8, label="Récit d'opportunité")
    ax.plot(xs, ir, color=OR, lw=2.4, label="IRNP")
    i = ORDER.index(q)
    ax.scatter([i], [ir[i]], s=70, color=OR, zorder=5, edgecolor="white", lw=1.5)
    mean = sum(ir) / len(ir)
    ax.axhline(mean, color=MUT, lw=.9, ls="--"); ax.text(.2, 6, f"– – moyenne {ORDER[0][:4]}–{q} : {fr(mean)}", fontsize=8.5, color=MUT, bbox=dict(facecolor="white", edgecolor="none", pad=1.5, alpha=.85))
    ax.annotate(f"{q} : {fr(ir[i])}", (i, ir[i]), xytext=(-8, 12), textcoords="offset points", ha="right", fontsize=10, fontweight="bold", color=INK)
    ax.axvspan(i - .5, i + .5, color=G4, alpha=.12, lw=0)
    ax.set_xticks([k for k, n in enumerate(ORDER) if n.endswith("T1")], [n[:4] for n in ORDER if n.endswith("T1")])
    ax.set_ylim(0, 100); ax.set_yticks([20, 40, 60, 80]); ax.grid(axis="y", color=LN, lw=.6, ls=":")
    ax.legend(frameon=False, loc="upper left", ncol=2, fontsize=9)
    ax.set_xlim(-.5, len(ORDER) - .5)
    return svg(fig)


def chart_comp(prev, cur):
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    names = [n for _, n in CN][::-1]; keys = [k for k, _ in CN][::-1]
    y = range(len(keys))
    a = [QS[prev][k] for k in keys]; b = [QS[cur][k] for k in keys]
    for yy, x0, x1 in zip(y, a, b):
        ax.plot([x0, x1], [yy, yy], color=LN, lw=6, solid_capstyle="round", zorder=1)
    ax.scatter(a, y, s=60, color="#9aa5a0", zorder=3, label=prev)
    ax.scatter(b, y, s=80, color=[AQ if k == "O" else OR for k in keys], zorder=4, label=cur, edgecolor="white", lw=1)
    for yy, x0, x1 in zip(y, a, b):
        ax.text(103, yy, f"{fr(x0)} → {fr(x1)}", va="center", fontsize=10, color=INK)
    ax.axvline(50, color=MUT, lw=.8, ls="--"); ax.text(50, len(keys) - .35, "moyenne 2022–2026", fontsize=8, color=MUT, ha="center")
    ax.set_yticks(list(y), names, fontsize=10.5); ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100])
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1.0), ncol=2, fontsize=9)
    return svg(fig)


def chart_sect(q):
    ir = QS[q]["IRNP"]
    rows = sorted([(n, imp(m, c, ir), MX[tc(thr(m, ir))][vc(V(c))]) for n, m, c in EX], key=lambda r: r[1])
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    y = range(len(rows))[::-1]
    ax.barh(list(y), [-r[1] for r in rows], color=[CLC[r[2]] for r in rows], height=.62)
    for yy, r in zip(y, rows):
        ax.text(-r[1] + .006, yy, f"{fr(r[1], 2)} pt", va="center", fontsize=8.5, color=INK)
    ax.set_yticks(list(y), [r[0] for r in rows], fontsize=9)
    ax.set_xlabel("Manque à gagner estimé, en points de croissance annuelle", fontsize=9)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    ax.set_xlim(0, max(-r[1] for r in rows) * 1.25)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: fr(v, 2)))
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=CLC[k], label=f"Risque {k.lower()}") for k in ["Critique", "Fort", "Intermédiaire", "Faible"]],
              frameon=False, fontsize=8.5, loc="lower right")
    return svg(fig)


def chart_weeks(start, end, marks):
    W = [w for w in D["weeks"] if start <= w["week"] <= end]
    fig, ax = plt.subplots(figsize=(7.2, 2.5))
    xs = range(len(W)); v = [w["IRNP"] for w in W]
    ma = [sum(v[max(0, i - 3):i + 1]) / len(v[max(0, i - 3):i + 1]) for i in range(len(v))]
    ax.plot(xs, v, color=OR, lw=1, alpha=.45, marker="o", ms=3)
    ax.plot(xs, ma, color=OR, lw=2.4, label="Moyenne sur 4 semaines")
    for j, (wk, lab) in enumerate(marks):
        if wk in [w["week"] for w in W]:
            i = [w["week"] for w in W].index(wk)
            ax.axvline(i, color=G6, lw=.9, ls="--")
            ax.text(i + (.2 if j else -.2), 96 if j else 88, lab, fontsize=9, color=G8, va="top", ha="left" if j else "right")
    ax.set_xticks(list(xs)[::2], [f"{w['week'][8:10]}/{w['week'][5:7]}" for w in W][::2], fontsize=8.5)
    ax.set_ylim(0, 100); ax.set_yticks([20, 40, 60, 80]); ax.grid(axis="y", color=LN, lw=.6, ls=":")
    ax.legend(frameon=False, loc="lower left", fontsize=9)
    return svg(fig)


def chart_fc(q):
    phi, sig, mu, fc = ar1(q)
    hist = [k for k in ORDER if k <= q][-8:]
    hv = [QS[k]["IRNP"] for k in hist]
    fig, ax = plt.subplots(figsize=(7.2, 2.7))
    n = len(hist); xs = list(range(n)); fx = list(range(n - 1, n + 4))
    lo95 = [hv[-1]] + [f[4] for f in fc]; hi95 = [hv[-1]] + [f[5] for f in fc]
    lo80 = [hv[-1]] + [f[2] for f in fc]; hi80 = [hv[-1]] + [f[3] for f in fc]
    ax.fill_between(fx, lo95, hi95, color=OR, alpha=.13, lw=0, label="Intervalle 95 %")
    ax.fill_between(fx, lo80, hi80, color=OR, alpha=.28, lw=0, label="Intervalle 80 %")
    ax.plot(xs, hv, color=OR, lw=2.4, marker="o", ms=4)
    ax.plot(fx, [hv[-1]] + [f[1] for f in fc], color=OR, lw=2.2, ls="--", marker="o", ms=3.5, label="Prévision centrale")
    ax.axhline(mu, color=MUT, lw=.8, ls=":"); ax.text(n + 3, mu + 2, f"niveau d'équilibre {fr(mu)}", fontsize=8.5, color=MUT, ha="right")
    ax.axvline(n - 1, color=MUT, lw=.8, ls="--")
    ax.set_xticks(list(range(n + 4)), hist + [f[0] for f in fc], fontsize=8.5, rotation=0)
    ax.set_ylim(0, 100); ax.set_yticks([20, 40, 60, 80]); ax.grid(axis="y", color=LN, lw=.6, ls=":")
    ax.legend(frameon=False, loc="upper left", fontsize=8.5, ncol=3)
    return svg(fig)


def chart_articles(q):
    ks = [k for k in ORDER if k <= q]
    v = [QS[k]["articles"] for k in ks]
    fig, ax = plt.subplots(figsize=(7.2, 2.4))
    ax.bar(range(len(ks)), v, color=[OR if k == q else "#b9c4bf" for k in ks], width=.7)
    i = len(ks) - 1
    ax.text(i, v[i] * 1.02, f"{v[i]:,}".replace(",", " "), ha="center", va="bottom", fontsize=9, fontweight="bold", color=INK)
    ax.set_xticks([j for j, k in enumerate(ks) if k.endswith("T1")], [k[:4] for k in ks if k.endswith("T1")])
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{int(x):,}".replace(",", " ")))
    ax.grid(axis="y", color=LN, lw=.6, ls=":"); ax.set_ylabel("Articles par trimestre", fontsize=9)
    return svg(fig)


def descriptive(q):
    ks = [k for k in ORDER if k <= q]; ir = [QS[k]["IRNP"] for k in ks]; cur = ir[-1]
    mean = sum(ir) / len(ir); mx = max(ir); mn = min(ir)
    rank = sorted(ir, reverse=True).index(cur) + 1
    prevq = ks[-2]; yago = ks[-5] if len(ks) >= 5 else ks[0]
    ma4 = sum(ir[-4:]) / 4; ma4p = sum(ir[-8:-4]) / 4
    above = [k for k in ks[:-1] if QS[k]["IRNP"] >= cur]
    if not above:
        since = "son plus haut niveau depuis le début de la série en 2022"
    elif above[-1] != prevq and rank <= 3:
        since = f"son plus haut niveau depuis {above[-1]}"
    else:
        since = f"le {'deuxième' if rank == 2 else 'troisième' if rank == 3 else str(rank) + 'e'} niveau le plus élevé sur {len(ks)} trimestres"
    contrib = sorted([(0.3 * QS[q]['T'], "la tonalité"), (0.25 * QS[q]['C'], "la concentration sur le risque"), (0.2 * QS[q]['I'], "la crédibilité institutionnelle"),
                      (0.15 * QS[q]['E'], "l'exposition aux médias des investisseurs"), (0.1 * QS[q]['M'], "l'attention des marchés")], reverse=True)
    hi = [n for k, n in CN if k != "O" and QS[q][k] >= 60]
    p1 = (f"Sur l'ensemble de la période {ks[0]}–{q}, l'IRNP oscille entre {fr(mn)} ({ks[ir.index(mn)]}) et {fr(mx)} ({ks[ir.index(mx)]}), autour d'une moyenne de {fr(mean)}. "
          f"À {fr(cur)}, le trimestre se situe {'au-dessus' if cur > mean else 'en dessous'} de cette moyenne de {fr(abs(cur - mean))} points : c'est {since}.")
    p2 = (f"Par rapport au trimestre précédent ({prevq}), l'indice varie de {sg(cur - QS[prevq]['IRNP'])} points ; sur un an ({yago}), de {sg(cur - QS[yago]['IRNP'])} points. "
          f"La moyenne mobile sur quatre trimestres atteint {fr(ma4)}, contre {fr(ma4p)} un an plus tôt : la tendance de fond est {'à la hausse' if ma4 > ma4p + 1 else 'à la baisse' if ma4 < ma4p - 1 else 'stable'}.")
    p3 = (f"Les contributions les plus fortes au niveau de l'indice viennent de {contrib[0][1]} ({fr(contrib[0][0])} points) et de {contrib[1][1]} ({fr(contrib[1][0])} points). "
          + (f"{['Une','Deux','Trois','Quatre','Cinq'][len(hi)-1]} composante{'s' if len(hi) > 1 else ''} dépasse{'nt' if len(hi) > 1 else ''} 60 : {', '.join(h.lower() for h in hi)}. " if hi else "Aucune composante ne dépasse 60. ")
          + f"Le récit d'opportunité s'établit à {fr(QS[q]['O'])}, {'au-dessus' if QS[q]['O'] >= 50 else 'en dessous'} de sa moyenne de long terme.")
    return [p1, p2, p3]


def stats_table(q):
    ks = [k for k in ORDER if k <= q]; prevq = ks[-2]
    a = QS[q]["articles"]; ap = QS[prevq]["articles"]; avg = sum(QS[k]["articles"] for k in ks) / len(ks); tot = sum(QS[k]["articles"] for k in ks)
    e = qsum("eco", q) or 1
    rows = [("Articles analysés sur le trimestre", f"{a:,}".replace(",", " ")),
            (f"Variation par rapport à {prevq}", f"{sg(100 * (a - ap) / ap)} %"),
            (f"Moyenne trimestrielle {ks[0][:4]}–{q}", f"{avg:,.0f}".replace(",", " ")),
            (f"Total cumulé depuis {ks[0]}", f"{tot:,}".replace(",", " "))]
    rows += [(f"Articles en {m}", f"{c:,}".replace(",", " ")) for m, c in months(q)]
    rows += [("Part des articles centrés sur la dette et le défaut", f"{fr(100 * qsum('risk', q) / e)} %"),
             ("Part des articles sur la dette cachée, l'audit ou la transparence", f"{fr(100 * qsum('cred', q) / e)} %"),
             ("Part des articles sur les eurobonds, rendements et notations", f"{fr(100 * qsum('mkt', q) / e)} %"),
             ("Part des articles au ton positif sur le gaz, l'investissement ou la croissance", f"{fr(100 * qsum('opp', q) / e)} %"),
             ("Articles dans Reuters, Bloomberg, FT, The Economist ou WSJ (sites payants peu référencés par GDELT)", f"{int(qsum('inv', q))}"),
             ("Tonalité moyenne GDELT (négatif = défavorable)", fr(QS[q]["tone"] or 0, 2))]
    return "<table><thead><tr><th>Indicateur</th><th class='n'>" + q + "</th></tr></thead><tbody>" + "".join(f"<tr><td>{a}</td><td class='n'>{b}</td></tr>" for a, b in rows) + "</tbody></table>"


def gauge(v):
    import math
    cx, cy, R, r = 160, 150, 118, 84
    pt = lambda x, rr: (cx + rr * math.cos(math.pi * (1 - x / 100)), cy - rr * math.sin(math.pi * (1 - x / 100)))
    s, a0 = "", 0
    for t, _, c in LV:
        a1 = min(t, 100); x1, y1 = pt(a0 + .7, R); x2, y2 = pt(a1 - .7, R); x3, y3 = pt(a1 - .7, r); x4, y4 = pt(a0 + .7, r)
        s += f'<path d="M{x1:.1f} {y1:.1f}A{R} {R} 0 0 1 {x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}A{r} {r} 0 0 0 {x4:.1f} {y4:.1f}Z" fill="{c}" opacity="{1 if v >= a0 else .3}"/>'
        a0 = a1
    nx, ny = pt(v, R - 6)
    s += f'<line x1="{cx}" y1="{cy}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="#fff" stroke-width="5" stroke-linecap="round"/><circle cx="{cx}" cy="{cy}" r="9" fill="#fff"/>'
    s += f'<text x="{cx}" y="{cy + 58}" text-anchor="middle" font-size="44" font-weight="700" fill="#fff">{fr(v)}</text>'
    s += f'<text x="{cx}" y="{cy + 82}" text-anchor="middle" font-size="14" fill="{G3}" font-weight="700">IRNP · niveau {lev(v)[1].lower()}</text>'
    return f'<svg viewBox="0 10 320 240" width="300" height="225" xmlns="http://www.w3.org/2000/svg">{s}</svg>'


CSS = """
@page{size:A4;margin:22mm 20mm 20mm 20mm}
*{box-sizing:border-box}
body{margin:0;font-family:Arial,"Liberation Sans",sans-serif;font-size:12pt;line-height:1.25;color:#1E2723}
h1,h2,h3{font-family:Arial,"Liberation Sans",sans-serif;font-weight:700;color:#0A3A2A;margin:0}
.kick{font-size:9pt;font-weight:700;color:#1B7A58;letter-spacing:.06em;text-transform:uppercase;margin-bottom:4pt}
h1.t{font-size:20pt;line-height:1.15;margin:0 0 8pt}
.lead{font-size:12pt;color:#3c4842;margin:0 0 12pt}
.res{background:#F1F7F4;border-left:4pt solid #1B7A58;padding:10pt 14pt;margin:0 0 12pt;border-radius:0 6pt 6pt 0}
.res h3{font-size:12pt;margin:0 0 4pt;color:#0F4D3A}
.res ul{margin:0;padding-left:14pt}.res li{margin:0 0 3pt}
.kf{display:flex;gap:8pt;margin:0 0 14pt}
.kf div{flex:1;border:1pt solid #D6DDD9;border-radius:6pt;padding:8pt 10pt}
.kf b{display:block;font-size:20pt;color:#0A3A2A;line-height:1.1}.kf span{font-size:9pt;color:#5E6964;line-height:1.2;display:block;margin-top:2pt}
h2{font-size:15pt;margin:18pt 0 8pt;display:block;padding-bottom:5pt;border-bottom:1.2pt solid #D6DDD9;break-after:avoid;page-break-after:avoid}
h2 .n{display:inline-block;width:20pt;height:20pt;line-height:20pt;text-align:center;border-radius:50%;background:#0F4D3A;color:#fff;font-size:11pt;margin-right:8pt;vertical-align:1pt}
h2+*{break-before:avoid;page-break-before:avoid}
p{margin:0 0 8pt;text-align:justify}
ul{margin:0 0 8pt;padding-left:16pt}li{margin-bottom:3pt}
figure{margin:6pt 0 12pt;break-inside:avoid}
figure svg{width:100%;height:auto;display:block}
figcaption{font-size:9.5pt;color:#5E6964;margin-top:3pt}
figcaption b{color:#0F4D3A}
table{border-collapse:collapse;width:100%;font-size:10.5pt;margin:4pt 0 10pt;break-inside:avoid}
th{background:#0F4D3A;color:#fff;font-weight:700;text-align:left;padding:5pt 7pt}
td{padding:4pt 7pt;border-bottom:.6pt solid #D6DDD9}td.n,th.n{text-align:right}
tr:nth-child(even) td{background:#F6FAF8}
.box{background:#F6FAF8;border:1pt solid #D6DDD9;border-radius:6pt;padding:8pt 12pt;font-size:10pt;margin:12pt 0;break-inside:avoid}
.box h3{font-size:11pt;margin:0 0 4pt}
.src{font-size:9.5pt;padding-left:16pt}.src li{margin-bottom:2pt}.src a{color:#1B7A58;text-decoration:none;word-break:break-all}
sup{color:#1B7A58;font-size:8pt}
"""

COVER_CSS = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{margin:0;font-family:Arial,"Liberation Sans",sans-serif}
.cv{width:210mm;height:297mm;position:relative;overflow:hidden;background:linear-gradient(160deg,#0A3A2A 0%,#0F4D3A 62%,#16604a 100%);color:#fff}
.cv .band{position:absolute;left:0;right:0;top:0;height:16mm;background:#072b1f;display:flex;align-items:center;justify-content:space-between;padding:0 18mm;font-size:10pt;color:rgba(255,255,255,.85)}
.cv .band b{font-size:13pt;color:#fff}.cv .band b span{color:#8FDDB8}
.arc1{position:absolute;right:-60mm;top:40mm;width:190mm;height:190mm;border-radius:50%;border:16mm solid rgba(143,221,184,.10)}
.arc2{position:absolute;right:-20mm;top:80mm;width:110mm;height:110mm;border-radius:50%;border:7mm solid rgba(79,181,138,.18)}
.ct{position:absolute;left:18mm;right:18mm;top:42mm}
.lab{font-size:10pt;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#8FDDB8;margin-bottom:8mm}
.q{display:inline-block;background:#8FDDB8;color:#0A3A2A;font-weight:700;font-size:12pt;padding:2.5mm 5mm;border-radius:2mm;margin-bottom:8mm}
h1{font-size:30pt;line-height:1.12;margin:0 0 7mm;max-width:150mm}
.msg{font-size:15pt;font-weight:700;color:#8FDDB8;line-height:1.3;margin:0 0 5mm;max-width:150mm}
.sub{font-size:13pt;line-height:1.35;color:rgba(255,255,255,.86);max-width:140mm}
.gg{position:absolute;left:18mm;top:170mm;background:rgba(255,255,255,.06);border:1px solid rgba(255,255,255,.16);border-radius:5mm;padding:6mm 8mm 4mm}
.kp{position:absolute;left:112mm;top:178mm;right:18mm;display:flex;flex-direction:column;gap:5mm}
.kp div{border-left:2px solid #8FDDB8;padding-left:4mm}.kp b{display:block;font-size:20pt;line-height:1.1}.kp span{font-size:10pt;color:rgba(255,255,255,.8)}
.ft{position:absolute;left:18mm;right:18mm;bottom:16mm;border-top:1px solid rgba(255,255,255,.25);padding-top:6mm;display:flex;justify-content:space-between;font-size:10pt;color:rgba(255,255,255,.85);line-height:1.5}
.ft b{color:#fff;font-size:11pt}
"""


def comp_table(prev, cur):
    r = "".join(f"<tr><td>{n}</td><td class='n'>{fr(QS[prev][k])}</td><td class='n'><b>{fr(QS[cur][k])}</b></td><td class='n'>{sg(QS[cur][k]-QS[prev][k])}</td></tr>" for k, n in CN)
    return f"<table><thead><tr><th>Composante</th><th class='n'>{prev}</th><th class='n'>{cur}</th><th class='n'>Variation</th></tr></thead><tbody>{r}<tr><td><b>IRNP</b></td><td class='n'>{fr(QS[prev]['IRNP'])}</td><td class='n'><b>{fr(QS[cur]['IRNP'])}</b></td><td class='n'><b>{sg(QS[cur]['IRNP']-QS[prev]['IRNP'])}</b></td></tr></tbody></table>"


def body_html(n):
    q, p = n["q"], n["prev"]
    fig = 0
    def F(svgc, cap):
        nonlocal fig; fig += 1
        return f"<figure>{svgc}<figcaption><b>Graphique {fig}.</b> {cap}</figcaption></figure>"
    phi, sig, mu, fc = ar1(q)
    h = f"<div class='kick'>Note trimestrielle n° {n['num']} · {q} · {n['period']}</div><h1 class='t'>Résumé</h1>"
    h += f"<p class='lead'><b>{n['old_title']}.</b> {n['abstract']}</p><div class='res'><h3>Ce qu'il faut retenir</h3><ul>" + "".join(f"<li>{x}</li>" for x in n["bref"]) + f"</ul></div><div class='res' style='border-left-color:#f47230;background:#FDF4EE'><h3>Perspectives</h3><p style='margin:0'>{n['prev_txt'][0]}</p></div><div style='break-after:page'></div>"
    h += "<h2><span class='n'>1</span>Analyse descriptive de l'évolution du risque narratif</h2>"
    h += F(chart_irnp(q), f"IRNP et indice du récit d'opportunité par trimestre, {ORDER[0]}–{q}. Échelle : 50 = moyenne des trimestres depuis 2022. Source : scan GDELT, calculs Impact ON.")
    h += "".join(f"<p>{x}</p>" for x in descriptive(q))
    h += f"<h2><span class='n'>2</span>Ce qui a porté le récit</h2>" + "".join(f"<p>{x}</p>" for x in n["events"])
    if n.get("weeks"):
        h += F(chart_weeks(*n["weeks"]), "IRNP hebdomadaire sur le trimestre et moyenne mobile sur 4 semaines. Les semaines peu couvertes sont volatiles.")
    h += f"<h2><span class='n'>3</span>Lecture par composante</h2>"
    h += F(chart_comp(p, q), f"Score de chaque composante, {p} (gris) et {q} (couleur). Les composantes de risque au-dessus de 50 tirent l'indice vers le haut.")
    h += comp_table(p, q) + "".join(f"<p>{x}</p>" for x in n["comp"])
    h += f"<h2><span class='n'>4</span>Secteurs exposés</h2>" + "".join(f"<p>{x}</p>" for x in n["sect"])
    h += F(chart_sect(q), f"Manque à gagner estimé par secteur en {q}, par rapport à un récit apaisé, et niveau de risque de la matrice menace × vulnérabilité.")
    h += f"<h2><span class='n'>5</span>Points de vigilance et prévisions</h2>"
    h += F(chart_fc(q), f"IRNP observé jusqu'en {q} et prévision sur quatre trimestres, avec intervalles à 80 % et 95 %. Modèle autorégressif d'ordre 1 estimé sur les trimestres {ORDER[0]}–{q}.")
    h += "<table><thead><tr><th>Trimestre</th><th class='n'>Prévision centrale</th><th class='n'>Intervalle 80 %</th><th class='n'>Intervalle 95 %</th></tr></thead><tbody>" + "".join(
        f"<tr><td>{f[0]}</td><td class='n'><b>{fr(f[1])}</b></td><td class='n'>{fr(f[2])} – {fr(f[3])}</td><td class='n'>{fr(f[4])} – {fr(f[5])}</td></tr>" for f in fc) + "</tbody></table>"
    h += (f"<p>Estimé sur les données disponibles à la fin du trimestre, le modèle prévoit un retour progressif de l'indice vers son niveau d'équilibre ({fr(mu)}) : "
          f"{fr(fc[0][1])} au trimestre suivant, puis {fr(fc[3][1])} à l'horizon d'un an. La persistance estimée de l'indice est de {fr(phi, 2)} et l'erreur trimestrielle de {fr(sig)} points : "
          f"l'intervalle à 80 % du trimestre suivant va de {fr(fc[0][2])} à {fr(fc[0][3])}, ce qui laisse une large place aux chocs d'actualité.</p>")
    h += "".join(f"<p>{x}</p>" for x in n["prev_txt"])
    h += "<p><b>Points de vigilance pour les prochains trimestres :</b></p><ul>" + "".join(f"<li>{x}</li>" for x in n["vig"]) + "</ul>"
    h += f"<h2><span class='n'>6</span>Statistiques sur les articles collectés</h2>"
    h += F(chart_articles(q), f"Nombre d'articles sur l'économie sénégalaise analysés par trimestre, {ORDER[0]}–{q}. Source : base GDELT (presse en ligne mondiale, plus de 65 langues).")
    h += stats_table(q)
    return f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head><body>{h}</body></html>"


def cover_html(n):
    return f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><style>{COVER_CSS}</style></head><body><div class="cv">
<div class="band"><b>Impact <span>ON</span></b><span>Baromètre du risque narratif — Sénégal</span></div>
<div class="arc1"></div><div class="arc2"></div>
<div class="ct"><div class="lab">Note trimestrielle d'analyse n° {n['num']}</div><div class="q">{n['q']} · {n['period']}</div>
<h1>{n['title']}</h1><div class="msg">{n['old_title']}</div><div class="sub">{n['abstract']}</div></div>
<div class="gg">{gauge(QS[n['q']]['IRNP'])}</div>
<div class="kp">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in n['kf'][1:])}</div>
<div class="ft"><div><b>Impact ON</b><br>Baromètre du risque narratif</div><div style="text-align:right"><b>Décembre 2026</b><br>impact-on.github.io/risque-narratif</div></div>
</div></body></html>"""


NOTES = json.load(open("/home/claude/notes/notes.json"))


async def render():
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = await b.new_page()
        for n in NOTES:
            await pg.set_content(cover_html(n), wait_until="load")
            cov = await pg.pdf(format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            await pg.set_content(body_html(n), wait_until="load")
            foot = (f"<div style='width:100%;font-family:Arial,Liberation Sans,sans-serif;font-size:8pt;color:#5E6964;padding:0 20mm;display:flex;justify-content:space-between'>"
                    f"<span>Impact ON · Note trimestrielle {n['q']}</span><span></span></div>")
            bod = await pg.pdf(format="A4", print_background=True, display_header_footer=True, header_template="<span></span>", footer_template=foot,
                               margin={"top": "20mm", "bottom": "18mm", "left": "20mm", "right": "20mm"})
            w = PdfWriter()
            pages = [pg_ for part in (cov, bod) for pg_ in PdfReader(io.BytesIO(part)).pages]
            from reportlab.pdfgen import canvas as rlc
            from reportlab.lib.pagesizes import A4
            for k, page in enumerate(pages):
                if k:
                    buf = io.BytesIO(); c = rlc.Canvas(buf, pagesize=A4); c.setFont("Helvetica", 8); c.setFillColorRGB(.37, .41, .39)
                    c.drawRightString(A4[0] - 20 * 2.8346, 8.2 * 2.8346, f"Page {k + 1} / {len(pages)}"); c.save()
                    page.merge_page(PdfReader(io.BytesIO(buf.getvalue())).pages[0])
                w.add_page(page)
            w.compress_identical_objects(remove_identicals=True, remove_orphans=True)
            w.add_metadata({"/Title": f"{n['title']} — Note trimestrielle {n['q']}", "/Author": "Impact ON", "/Subject": "Baromètre du risque narratif — Sénégal"})
            path = os.path.join(OUT, f"note-irnp-{n['q'].lower()}.pdf")
            with open(path, "wb") as f:
                w.write(f)
            subprocess.run(["pdftoppm", "-png", "-f", "1", "-l", "1", "-scale-to", "600", path, os.path.join(OUT, f"couv-{n['q'].lower()}")], check=True)
            print(path, os.path.getsize(path) // 1024, "Ko")
        await b.close()

asyncio.run(render())
