#!/usr/bin/env python3
"""Scan médiatique du risque narratif sur l'économie sénégalaise (IRNP).

Source : API DOC 2.0 de GDELT (presse en ligne mondiale, plus de 65 langues).

  python3 scan_irnp.py fetch                         # télécharge les requêtes manquantes dans data/cache
  python3 scan_irnp.py build                         # construit data/irnp_scan.json à partir du cache

Les requêtes partent une à une, espacées, en respectant la limite de débit de GDELT.
Chaque réponse est conservée dans data/cache : l'historique depuis 2022 n'est téléchargé qu'une fois
par trimestre, la période récente et la nature du récit sont rafraîchies au plus toutes les 20 heures.
Bibliothèque standard uniquement.
"""
import json, os, sys, time, random, argparse, datetime as dt, urllib.parse, urllib.request
from collections import defaultdict

API = "https://api.gdeltproject.org/api/v2/doc/doc"
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
CACHE = os.path.join(ROOT, "data", "cache")
OUT = os.path.join(ROOT, "data", "irnp_scan.json")
FRESH_H = 20

SN = '(senegal OR sénégal OR senegalese)'
ECO = '(economy OR économie OR debt OR dette OR budget OR IMF OR FMI OR investment OR growth OR croissance)'
RISK = '(debt OR dette OR default OR restructuring OR restructuration OR downgrade OR arrears)'
CRED = '("hidden debt" OR "dette cachée" OR misreporting OR audit OR transparency OR corruption)'
INV = '(domain:reuters.com OR domain:bloomberg.com OR domain:ft.com OR domain:economist.com OR domain:wsj.com)'
MKT = '(eurobond OR bonds OR obligations OR yields OR Moody OR Fitch OR rating)'
OPP = '(gas OR gaz OR investment OR investissement OR growth OR croissance OR reform) tone>2'
BASE = f"{SN} {ECO}"
DIMS = {"eco": BASE, "risk": f"{SN} {RISK}", "cred": f"{SN} {CRED}", "inv": f"{SN} {INV}", "mkt": f"{SN} {MKT}", "opp": f"{SN} {OPP}"}
FRAMES = {
    "Dette et restructuration": '(debt OR dette OR restructuring OR restructuration OR default)',
    "FMI et bailleurs": '(IMF OR FMI OR "World Bank" OR "Banque mondiale")',
    "Notation et marchés": '(Moody OR Fitch OR rating OR notation OR eurobond OR yields)',
    "Politique et institutions": '(Sonko OR "Assemblée nationale" OR "National Assembly" OR dissolution OR opposition)',
    "Budget et fiscalité": '(budget OR tax OR impôt OR fiscal OR subsidy OR subvention)',
    "Hydrocarbures et énergie": '(gas OR gaz OR oil OR pétrole OR Sangomar OR electricity)',
    "Investissement et croissance": '(investment OR investissement OR growth OR croissance OR infrastructure)',
    "Social et emploi": '(jobs OR emploi OR unemployment OR chômage OR youth OR migration)',
}
# Mots-clés appliqués aux titres d'articles (français et anglais) pour classer le récit par thème.
FKW = {
    "Dette et restructuration": ["debt", "dette", "restructur", "default", "défaut", "arriér", "arrear"],
    "FMI et bailleurs": ["imf", "fmi", "world bank", "banque mondiale", "monetary fund", "monétaire"],
    "Notation et marchés": ["moody", "fitch", "s&p", "rating", "notation", "eurobond", "bond", "obligat", "yield", "rendement"],
    "Politique et institutions": ["sonko", "diomaye", "président faye", "president faye", "assemblée", "assembly", "dissolution", "opposition", "élection", "election", "législativ", "pastef"],
    "Budget et fiscalité": ["budget", "tax", "impôt", "fiscal", "subvention", "subsid", "loi de finances"],
    "Hydrocarbures et énergie": ["gas", "gaz", "oil", "pétrole", "sangomar", "énergie", "energy", "électricit", "electricit", "senelec"],
    "Investissement et croissance": ["invest", "growth", "croissance", "infrastructure", "startup", "export", "pib", "gdp"],
    "Social et emploi": ["job", "emploi", "chômage", "unemploy", "youth", "jeune", "migra", "prix", "price", "grève", "strike"],
}


# Un titre est retenu s'il porte explicitement sur le Sénégal.
REL = ["senegal", "sénégal", "senegalese", "sénégalais", "dakar", "sonko", "diomaye", "faye", "senelec", "petrosen", "sonatel", "thiès", "saint-louis", "ziguinchor", "touba", "sangomar"]


def relevant(title):
    t = (title or "").lower()
    return any(k in t for k in REL)


def now():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def quarter_start(d):
    return dt.datetime(d.year, 3 * ((d.month - 1) // 3) + 1, 1)


def specs():
    """(clé, requête, mode, paramètres, validité en heures ; None = permanente)."""
    n = now()
    qs = quarter_start(n)
    hist = {"startdatetime": "20220101000000", "enddatetime": qs.strftime("%Y%m%d%H%M%S")}
    rec = {"startdatetime": (qs - dt.timedelta(days=200)).strftime("%Y%m%d000000"), "enddatetime": n.strftime("%Y%m%d%H%M%S")}
    tag = qs.strftime("%Y%m")
    out = []
    for k, q in DIMS.items():
        out.append((f"hist_{k}_{tag}", q, "timelinevolraw", hist, None))
        out.append((f"rec_{k}", q, "timelinevolraw", rec, FRESH_H))
    out.append((f"hist_tone_{tag}", BASE, "timelinetone", hist, None))
    out.append(("rec_tone", BASE, "timelinetone", rec, FRESH_H))
    out.append(("art_30d", BASE, "artlist", {"timespan": "30d", "maxrecords": "250", "sort": "datedesc"}, FRESH_H))
    out.append(("art_prev30", BASE, "artlist", {"startdatetime": (n - dt.timedelta(days=60)).strftime("%Y%m%d000000"),
                                                "enddatetime": (n - dt.timedelta(days=30)).strftime("%Y%m%d000000"),
                                                "maxrecords": "250", "sort": "datedesc"}, FRESH_H))
    out.append(("art_inv", f"{SN} {INV}", "artlist", {"timespan": "30d", "maxrecords": "30", "sort": "datedesc"}, FRESH_H))
    return out


def cpath(key):
    return os.path.join(CACHE, key + ".json")


def fresh(key, hours):
    p = cpath(key)
    if not os.path.exists(p):
        return False
    if hours is None:
        return True
    try:
        ts = json.load(open(p, encoding="utf-8"))["fetched"]
        return (now() - dt.datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ")).total_seconds() < hours * 3600
    except Exception:
        return False


def fetch_one(query, mode, params, deadline):
    p = {"query": query, "mode": mode, "format": "json"}
    p.update(params)
    url = API + "?" + urllib.parse.urlencode(p)
    attempt = 0
    while time.time() < deadline:
        attempt += 1
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ImpactON-IRNP/1.1 (+https://impact-on.github.io)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read().decode("utf-8", "replace")
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                print(f"  réponse non JSON : {raw[:150]!r}", flush=True)
                return None
        except Exception as e:
            wait = min(30 * attempt, 300) + random.uniform(0, 10)  # attente croissante si GDELT demande de ralentir
            print(f"  essai {attempt} : {e} ; nouvel essai dans {wait:.0f} s", flush=True)
            time.sleep(wait)
    return None


def cmd_fetch(shard, nshards, budget_min):
    os.makedirs(CACHE, exist_ok=True)
    deadline = time.time() + budget_min * 60
    todo = [s for i, s in enumerate(specs()) if i % nshards == shard]
    for key, q, mode, params, hours in todo:
        if fresh(key, hours):
            print(f"{key} : déjà à jour", flush=True)
            continue
        print(f"{key} : {mode} …", flush=True)
        js = fetch_one(q, mode, params, deadline)
        if js is not None:
            with open(cpath(key), "w", encoding="utf-8") as f:
                json.dump({"fetched": now().strftime("%Y-%m-%dT%H:%M:%SZ"), "query": q, "mode": mode, "params": params, "data": js}, f, ensure_ascii=False)
            print(f"{key} : OK", flush=True)
        time.sleep(10)


def load(key):
    p = cpath(key)
    return json.load(open(p, encoding="utf-8"))["data"] if os.path.exists(p) else None


def vol(js):
    out = {}
    if js and js.get("timeline"):
        for p in js["timeline"][0].get("data", []):
            d = p["date"][:8]
            v, n = out.get(d, (0.0, 0.0))
            out[d] = (v + float(p.get("value") or 0), n + float(p.get("norm") or 0))
    return out


def tone(js):
    out = {}
    if js and js.get("timeline"):
        for p in js["timeline"][0].get("data", []):
            out[p["date"][:8]] = float(p.get("value") or 0)
    return out


def qkey(d):
    return f"{d[:4]}T{(int(d[4:6]) - 1) // 3 + 1}"


def wkey(d):
    day = dt.date(int(d[:4]), int(d[4:6]), int(d[6:8]))
    return (day - dt.timedelta(days=day.weekday())).isoformat()


def pct(v, p):
    v = sorted(v)
    i = (len(v) - 1) * p
    lo, hi = int(i), min(int(i) + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def cmd_build():
    tag = quarter_start(now()).strftime("%Y%m")
    series, missing = {}, []
    for k in list(DIMS) + ["tone"]:
        h, r = load(f"hist_{k}_{tag}"), load(f"rec_{k}")
        if h is None or r is None:
            missing.append(k)
            continue
        if k == "tone":
            s = tone(h); s.update(tone(r))
        else:
            s = vol(h); s.update(vol(r))
        series[k] = s
    if missing:
        print("Séries manquantes, fichier public inchangé :", missing)
        return 0
    eco, tn = series["eco"], series["tone"]

    def ratios(key):
        A = {k: defaultdict(lambda: [0.0, 0.0]) for k in DIMS}
        for k in DIMS:
            for d, (v, n) in series[k].items():
                A[k][key(d)][0] += v
                A[k][key(d)][1] += n
        tnum, tden = defaultdict(float), defaultdict(float)
        for d, t in tn.items():
            w = eco.get(d, (0, 0))[0]
            if w > 0:
                tnum[key(d)] += t * w
                tden[key(d)] += w
        rows = {}
        for k, (v, n) in A["eco"].items():
            if v < 5:
                continue
            rows[k] = {"articles": int(v), "tone": tnum[k] / tden[k] if tden[k] else None,
                       "C": A["risk"][k][0] / v, "I": A["cred"][k][0] / v, "E": A["inv"][k][0] / (n or 1) * 1e6,
                       "M": A["mkt"][k][0] / v, "O": A["opp"][k][0] / v}
        return rows

    qr = ratios(qkey)
    cur = qkey(now().strftime("%Y%m%d"))
    done = [q for q in sorted(qr) if q != cur]
    # Échelle : 50 = moyenne des trimestres clos depuis 2022 ; chaque écart-type ajoute ou retire 15 points.
    bounds, sc = {}, {}
    for dim in ["C", "I", "E", "M", "O", "T"]:
        vals = [(-(qr[q]["tone"] or 0) if dim == "T" else qr[q][dim]) for q in done]
        mu = sum(vals) / len(vals)
        sd = (sum((v - mu) ** 2 for v in vals) / max(len(vals) - 1, 1)) ** 0.5 or 1.0
        bounds[dim] = {"mean": mu, "sd": sd}
        sc[dim] = (lambda mu, sd: (lambda x: max(0.0, min(100.0, 50 + 15 * (x - mu) / sd))))(mu, sd)

    def score(r):
        s = {d: round(sc[d](r[d]), 1) for d in ["C", "I", "E", "M", "O"]}
        s["T"] = round(sc["T"](-(r["tone"] or 0)), 1)
        s["IRNP"] = round(0.30 * s["T"] + 0.25 * s["C"] + 0.20 * s["I"] + 0.15 * s["E"] + 0.10 * s["M"], 1)
        return s

    quarters = [{"q": q, "partial": q == cur, "articles": qr[q]["articles"],
                 "tone": round(qr[q]["tone"], 2) if qr[q]["tone"] is not None else None, **score(qr[q])} for q in sorted(qr)]
    wr = ratios(wkey)
    weeks = [{"week": w, "articles": wr[w]["articles"], **score(wr[w])} for w in sorted(wr)[-27:-1]]

    def titles(key):
        js = load(key) or {}
        return [(a.get("title") or "").lower() for a in js.get("articles", []) if relevant(a.get("title"))]

    def counts(tt):
        c = {f: 0 for f in FKW}
        for t in tt:
            t = " " + t + " "
            for f, kws in FKW.items():
                if any(k in t for k in kws):
                    c[f] += 1
        return c

    t30, tp = titles("art_30d"), titles("art_prev30")
    c30, cp = counts(t30), counts(tp)
    tot, totp = sum(c30.values()) or 1, sum(cp.values()) or 1
    frames = [{"name": f, "last30": c30[f], "prev30": cp[f], "tone": None,
               "share": round(100 * c30[f] / tot, 1), "share_prev": round(100 * cp[f] / totp, 1)} for f in FKW]
    td = sorted(tn)
    narrative = {"frames": frames,
                 "tone_last30": round(sum(tn[d] for d in td[-30:]) / len(td[-30:]), 2) if td else None,
                 "tone_prev30": round(sum(tn[d] for d in td[-60:-30]) / len(td[-60:-30]), 2) if len(td) > 30 else None,
                 "volume_last30": int(sum(eco[d][0] for d in sorted(eco)[-30:])),
                 "titles_last30": len(t30), "titles_prev30": len(tp)}

    def arts(key, n):
        js = load(key) or {}
        return [{"title": (a.get("title") or "")[:220], "url": a.get("url"), "domain": a.get("domain"), "date": a.get("seendate"),
                 "lang": a.get("language")} for a in js.get("articles", []) if a.get("url") and relevant(a.get("title"))][:n]

    out = {"generated": now().strftime("%Y-%m-%dT%H:%MZ"),
           "source": "GDELT DOC 2.0 API (https://api.gdeltproject.org/api/v2/doc/doc)",
           "weights": {"T": 0.30, "C": 0.25, "I": 0.20, "E": 0.15, "M": 0.10},
           "queries": {"base": BASE, "risk": RISK, "cred": CRED, "inv": INV, "mkt": MKT, "opp": OPP, "frames": FKW},
           "bounds": bounds, "quarters": quarters, "weeks": weeks, "narrative": narrative,
           "articles": arts("art_30d", 250), "articles_investors": arts("art_inv", 30)}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"OK : {len(quarters)} trimestres, {len(weeks)} semaines, {len(out['articles'])} articles.")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["fetch", "build", "list"])
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--nshards", type=int, default=1)
    ap.add_argument("--budget", type=float, default=40)
    a = ap.parse_args()
    if a.cmd == "fetch":
        cmd_fetch(a.shard, a.nshards, a.budget)
    elif a.cmd == "list":
        for s in specs():
            print(s[0], s[2], "frais" if fresh(s[0], s[4]) else "à télécharger")
    else:
        sys.exit(cmd_build())
