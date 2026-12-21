#!/usr/bin/env python3
"""Panel pilote « récit et notations souveraines » : séries GDELT mensuelles 2022-2026 pour 8 pays africains.

Mêmes principes que le scan IRNP (API DOC 2.0 de GDELT), avec des thèmes définis pour la recherche :
  eco   : couverture économique du pays (dénominateur)
  dette : dette, défaut, restructuration, arriérés — sans les mots de la notation, pour éviter que les
          décisions des agences n'alimentent mécaniquement l'indicateur
  cred  : dette cachée, audit, transparence, corruption (crédibilité des comptes publics)
  pol   : élections, opposition, manifestations, coup d'État (récit politique)
  ton   : tonalité moyenne de la couverture économique

  python3 recherche/panel_gdelt.py fetch --budget 170   # une requête à la fois, cache dans recherche/panel/cache
  python3 recherche/panel_gdelt.py build                # recherche/panel/recit_mensuel.csv
"""
import json, os, sys, time, random, datetime as dt, urllib.parse, urllib.request
from collections import defaultdict

API = "https://api.gdeltproject.org/api/v2/doc/doc"
ROOT = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(ROOT, "panel", "cache")
OUT = os.path.join(ROOT, "panel", "recit_mensuel.csv")
START, END = "20220101000000", "20261201000000"

PAYS = {
    "SEN": "(senegal OR sénégal OR senegalese)",
    "CIV": '("ivory coast" OR "côte d\'ivoire" OR ivorian OR ivoirien)',
    "GHA": "(ghana OR ghanaian)",
    "KEN": "(kenya OR kenyan)",
    "NGA": "(nigeria OR nigerian OR nigérian)",
    "EGY": "(egypt OR égypte OR egyptian)",
    "ZMB": "(zambia OR zambie OR zambian)",
    "AGO": "(angola OR angolan)",
}
ECO = "(economy OR économie OR debt OR dette OR budget OR IMF OR FMI OR investment OR growth OR croissance)"
THEMES = {
    "eco": ECO,
    "dette": "(debt OR dette OR default OR restructuring OR restructuration OR arrears OR arriérés)",
    "cred": '("hidden debt" OR "dette cachée" OR misreporting OR audit OR transparency OR corruption)',
    "pol": '(election OR élection OR opposition OR protest OR manifestation OR coup OR parliament OR parlement)',
}


def specs():
    out = []
    for c, q in PAYS.items():
        for t, w in THEMES.items():
            out.append((f"{c}_{t}", f"{q} {w}", "timelinevolraw"))
        out.append((f"{c}_ton", f"{q} {ECO}", "timelinetone"))
    return out


def fetch_one(query, mode, deadline):
    p = {"query": query, "mode": mode, "format": "json", "startdatetime": START, "enddatetime": END}
    url = API + "?" + urllib.parse.urlencode(p)
    a = 0
    while time.time() < deadline:
        a += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ImpactON-recherche/1.0 (+https://impact-on.github.io)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read().decode("utf-8", "replace")
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                print(f"  réponse non JSON : {raw[:150]!r}", flush=True)
                return None
        except Exception as e:
            w = min(30 * a, 300) + random.uniform(0, 10)   # GDELT demande de ralentir : on attend de plus en plus
            print(f"  essai {a} : {e} ; nouvel essai dans {w:.0f} s", flush=True)
            time.sleep(w)
    return None


def fetch(budget):
    os.makedirs(CACHE, exist_ok=True)
    deadline = time.time() + budget * 60
    todo = [s for s in specs() if not os.path.exists(os.path.join(CACHE, s[0] + ".json"))]
    print(f"{len(todo)} requêtes à faire sur {len(specs())}", flush=True)
    for key, q, mode in todo:
        if time.time() > deadline:
            print("Budget atteint, la suite au prochain passage", flush=True)
            break
        js = fetch_one(q, mode, deadline)
        if js is not None:
            json.dump({"fetched": dt.datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"), "query": q, "mode": mode, "data": js},
                      open(os.path.join(CACHE, key + ".json"), "w"))
            print("OK", key, flush=True)
        time.sleep(6 + random.uniform(0, 2))   # une requête toutes les 6 à 8 s au plus


def series(key):
    p = os.path.join(CACHE, key + ".json")
    if not os.path.exists(p):
        return None
    js = json.load(open(p))["data"]
    out = defaultdict(lambda: [0.0, 0.0])
    for pt in (js.get("timeline") or [{}])[0].get("data", []):
        m = pt["date"][:4] + "-" + pt["date"][4:6]
        out[m][0] += float(pt.get("value") or 0)
        out[m][1] += 1
    return out


def build():
    rows = ["pays,mois,articles,part_dette,part_cred,part_pol,ton"]
    for c in PAYS:
        S = {t: series(f"{c}_{t}") for t in list(THEMES) + ["ton"]}
        if any(v is None for v in S.values()):
            print("incomplet :", c, [t for t, v in S.items() if v is None]); continue
        for m in sorted(S["eco"]):
            e = S["eco"][m][0]
            if e < 5:
                continue
            tn = S["ton"].get(m, [0, 0])
            rows.append(f"{c},{m},{int(e)},{S['dette'].get(m,[0])[0]/e:.5f},{S['cred'].get(m,[0])[0]/e:.5f},"
                        f"{S['pol'].get(m,[0])[0]/e:.5f},{(tn[0]/tn[1]) if tn[1] else '':.4}" if tn[1] else
                        f"{c},{m},{int(e)},{S['dette'].get(m,[0])[0]/e:.5f},{S['cred'].get(m,[0])[0]/e:.5f},{S['pol'].get(m,[0])[0]/e:.5f},")
    open(OUT, "w").write("\n".join(rows) + "\n")
    print(len(rows) - 1, "lignes ->", OUT)


if __name__ == "__main__":
    if sys.argv[1] == "fetch":
        fetch(float(sys.argv[sys.argv.index("--budget") + 1]) if "--budget" in sys.argv else 170)
    else:
        build()
