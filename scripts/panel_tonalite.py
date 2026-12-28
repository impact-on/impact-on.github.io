#!/usr/bin/env python3
"""Prolonge data/panel/tonalite_pays.csv (onglet Comparaison régionale) mois après mois.

  python3 scripts/panel_tonalite.py fetch --max 3 --budget 45   # quelques pays par jour, une requête à la fois
  python3 scripts/panel_tonalite.py build                       # ajoute les mois clos, sans réseau

Même méthode que la série déjà publiée : somme des articles et moyenne simple des tonalités quotidiennes.
Le Sénégal ne demande aucune requête : ses séries sont celles du scan quotidien de l'IRNP.
Un pays n'est interrogé qu'une fois par mois, une fois le mois clos. Un mois n'est publié que lorsque tous
les pays du panel l'ont, pour que la comparaison porte toujours sur la même période.
"""
import argparse, csv, datetime as dt, json, os, sys, time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scan_irnp as S

CSV = os.path.join(S.ROOT, "data", "panel", "tonalite_pays.csv")
ECO = S.BASE[len(S.SN) + 1:]
# Termes de recherche de chaque pays, identiques à ceux de la série publiée.
PAYS = {
    "SEN": S.SN,
    "CIV": '("ivory coast" OR "côte d\'ivoire" OR ivorian OR ivoirien)',
    "GHA": "(ghana OR ghanaian)",
    "KEN": "(kenya OR kenyan)",
    "NGA": "(nigeria OR nigerian OR nigérian)",
    "EGY": "(egypt OR égypte OR egyptian)",
    "ZMB": "(zambia OR zambie OR zambian)",
    "AGO": "(angola OR angolan)",
    "ZAF": '("south africa" OR "afrique du sud" OR "south african" OR "sud-africain")',
    "MAR": "(morocco OR maroc OR moroccan OR marocain)",
    "TUN": "(tunisia OR tunisie OR tunisian OR tunisien)",
    "CMR": "(cameroon OR cameroun OR cameroonian OR camerounais)",
    "GAB": "(gabon OR gabonese OR gabonais)",
    "COG": '("republic of congo" OR "congo-brazzaville" OR "congo brazzaville" OR brazzaville)',
    "BEN": "(benin OR bénin OR beninese OR béninois)",
    "BFA": '("burkina faso" OR burkinabe OR burkinabè)',
    "TGO": "(togo OR togolese OR togolais)",
    "NAM": "(namibia OR namibie OR namibian)",
    "BWA": "(botswana OR botswanan OR batswana)",
    "MOZ": "(mozambique OR moçambique OR mozambican)",
    "RWA": "(rwanda OR rwandan OR rwandais)",
    "UGA": "(uganda OR ouganda OR ugandan)",
    "ETH": "(ethiopia OR éthiopie OR ethiopian)",
    "TZA": "(tanzania OR tanzanie OR tanzanian)",
    "MUS": '(mauritius OR "île maurice" OR mauritian)',
}
RECUL = 3      # mois clos relus à chaque passage, car GDELT complète ses données après coup
DELAI = 2      # jours d'attente après la fin du mois
MODES = {"vol": "timelinevolraw", "ton": "timelinetone"}


def mois(d, n=0):
    k = d.year * 12 + d.month - 1 + n
    return dt.date(k // 12, k % 12 + 1, 1)


def dernier_clos(jour):
    """Dernier mois considéré comme clos à cette date (premier jour du mois)."""
    return mois(jour - dt.timedelta(days=DELAI), -1)


def lu(key):
    p = S.cpath(key)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def date_lecture(key):
    j = lu(key)
    return dt.date.fromisoformat(j["fetched"][:10]) if j else None


def fetch(nmax, budget):
    os.makedirs(S.CACHE, exist_ok=True)
    fin = time.time() + budget * 60
    cible = dernier_clos(S.now().date())
    if min(dernier_publie().values()) >= cible.isoformat()[:7]:
        print("Panel déjà à jour jusqu'à", cible.isoformat()[:7])
        return
    todo = []
    for c in PAYS:
        if c == "SEN":
            continue
        lectures = [date_lecture(f"panel_{c}_{m}") for m in MODES]
        if any(l is None or dernier_clos(l) < cible for l in lectures):
            todo.append(c)
    print(f"{len(todo)} pays à lire pour {cible.isoformat()[:7]} ; {min(nmax, len(todo))} aujourd'hui", flush=True)
    params = {"startdatetime": mois(cible, 1 - RECUL).strftime("%Y%m%d000000"),
              "enddatetime": mois(cible, 1).strftime("%Y%m%d000000")}
    for c in todo[:nmax]:
        for m, mode in MODES.items():
            key = f"panel_{c}_{m}"
            l = date_lecture(key)
            if l and dernier_clos(l) >= cible:
                continue
            if time.time() > fin:
                print("Budget atteint, la suite au prochain passage")
                return
            q = f"{PAYS[c]} {ECO}"
            js = S.fetch_one(q, mode, params, fin)
            if js and js.get("timeline"):
                with open(S.cpath(key), "w", encoding="utf-8") as f:
                    json.dump({"fetched": S.now().strftime("%Y-%m-%dT%H:%M:%SZ"), "query": q, "mode": mode,
                               "params": params, "data": js}, f, ensure_ascii=False)
                print(key, ": OK", flush=True)
            else:
                print(key, ": réponse vide, nouvel essai au prochain passage", flush=True)
            time.sleep(10)


def lire():
    with open(CSV, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def dernier_publie():
    d = {}
    for r in lire():
        d[r["pays"]] = max(d.get(r["pays"], ""), r["mois"])
    return {c: d.get(c, "") for c in PAYS}


def mensuel(vols, tons):
    """{mois: (articles, ton)} à partir de séries quotidiennes."""
    a, t = defaultdict(float), defaultdict(list)
    for d, (v, _) in vols.items():
        a[f"{d[:4]}-{d[4:6]}"] += v
    for d, x in tons.items():
        t[f"{d[:4]}-{d[4:6]}"].append(x)
    return {m: (int(a[m]), sum(t[m]) / len(t[m])) for m in a if a[m] >= 5 and t.get(m)}


def series(c):
    """Séries quotidiennes disponibles, premier mois entier et dernier mois clos couverts."""
    if c == "SEN":
        cles = ("rec_eco", "rec_tone")
    else:
        cles = (f"panel_{c}_vol", f"panel_{c}_ton")
    j = [lu(k) for k in cles]
    if None in j:
        return None
    debut = max(dt.datetime.strptime(x["params"]["startdatetime"][:8], "%Y%m%d").date() for x in j)
    debut = debut if debut.day == 1 else mois(debut, 1)
    clos = min(dernier_clos(dt.date.fromisoformat(x["fetched"][:10])) for x in j)
    return S.vol(j[0]["data"]), S.tone(j[1]["data"]), debut.isoformat()[:7], clos.isoformat()[:7]


def build():
    pub = {(r["pays"], r["mois"]): (int(r["articles"]), float(r["ton"])) for r in lire()}
    avant = dict(pub)
    limite = max(dernier_publie().values())
    neuf = {}
    for c in PAYS:
        s = series(c)
        if s:
            v, t, d, f = s
            neuf[c] = {m: x for m, x in mensuel(v, t).items() if d <= m <= f}
    # mois supplémentaires publiables : consécutifs et présents pour tous les pays
    while True:
        a, m = map(int, limite.split("-"))
        suiv = mois(dt.date(a, m, 1), 1).isoformat()[:7]
        manque = [c for c in PAYS if suiv not in neuf.get(c, {})]
        if manque:
            print(f"{suiv} : en attente de {', '.join(manque)}")
            break
        limite = suiv
    for c, ms in neuf.items():
        for m, x in ms.items():
            if m <= limite:
                pub[c, m] = x
    ordre = {c: i for i, c in enumerate(PAYS)}
    lignes = [f"{c},{m},{a},{round(t, 4)}" for (c, m), (a, t) in sorted(pub.items(), key=lambda z: (ordre.get(z[0][0], 99), z[0]))]
    with open(CSV, "w", encoding="utf-8") as f:
        f.write("pays,mois,articles,ton\n" + "\n".join(lignes) + "\n")
    rev = sum(1 for k in avant if (avant[k][0], round(avant[k][1], 4)) != (pub[k][0], round(pub[k][1], 4)))
    print(f"Panel : {len(ordre)} pays jusqu'à {limite}, {len(pub) - len(avant)} mois-pays ajoutés, {rev} révisés")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "build"])
    ap.add_argument("--max", type=int, default=3)
    ap.add_argument("--budget", type=float, default=45)
    a = ap.parse_args()
    fetch(a.max, a.budget) if a.cmd == "fetch" else build()
