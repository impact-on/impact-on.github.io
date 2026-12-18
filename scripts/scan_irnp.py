#!/usr/bin/env python3
"""Scan médiatique du risque narratif sur l'économie sénégalaise (IRNP).

Interroge l'API DOC 2.0 de GDELT (presse mondiale, plus de 65 langues), puis :
  1. reconstruit les cinq dimensions de l'IRNP et l'indice d'opportunité par trimestre depuis 2022 ;
  2. calcule une série hebdomadaire sur 26 semaines (suivi quasi en temps réel) ;
  3. décrit la nature du récit des 30 derniers jours (cadres thématiques, tonalité, articles récents).
Écrit data/irnp_scan.json. Bibliothèque standard uniquement. Lancé chaque jour par GitHub Actions.
"""
import json, os, sys, time, datetime as dt, urllib.parse, urllib.request
from collections import defaultdict

API = "https://api.gdeltproject.org/api/v2/doc/doc"
START = "20220101000000"
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "irnp_scan.json")
PAUSE = 12  # GDELT demande au plus une requête toutes les 5 secondes ; marge pour les IP partagées

SN = '(senegal OR sénégal OR senegalese)'
ECO = '(economy OR économie OR debt OR dette OR budget OR IMF OR FMI OR investment OR growth OR croissance)'
RISK = '(debt OR dette OR default OR restructuring OR restructuration OR downgrade OR arrears)'
CRED = '("hidden debt" OR "dette cachée" OR misreporting OR audit OR transparency OR corruption)'
INV = '(domain:reuters.com OR domain:bloomberg.com OR domain:ft.com OR domain:economist.com OR domain:wsj.com)'
MKT = '(eurobond OR bonds OR obligations OR yields OR Moody OR Fitch OR rating)'
OPP = '(gas OR gaz OR investment OR investissement OR growth OR croissance OR reform) tone>2'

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
POLITICAL = set()
log = []


def call(query, mode, **extra):
    params = {"query": query, "mode": mode, "format": "json"}
    params.update(extra)
    url = API + "?" + urllib.parse.urlencode(params)
    for attempt in range(6):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ImpactON-IRNP/1.0 (+https://impact-on.github.io)"})
            with urllib.request.urlopen(req, timeout=90) as r:
                raw = r.read().decode("utf-8", "replace")
            time.sleep(PAUSE)
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                log.append(f"{mode} réponse non JSON : {raw[:160]!r} | requête : {query[:90]}")
                return None
        except Exception as e:  # réseau, 429, délai
            log.append(f"{mode} tentative {attempt + 1} : {e}")
            time.sleep(30 * (attempt + 1))
    return None


def series(js):
    """{date 'YYYYMMDD': (valeur, norme)} à partir d'une réponse timeline."""
    out = {}
    if not js or not js.get("timeline"):
        return out
    for p in js["timeline"][0].get("data", []):
        d = p["date"][:8]
        v, n = out.get(d, (0.0, 0.0))
        out[d] = (v + float(p.get("value", 0) or 0), n + float(p.get("norm", 0) or 0))
    return out


def tone_series(js):
    out = {}
    if not js or not js.get("timeline"):
        return out
    for p in js["timeline"][0].get("data", []):
        out[p["date"][:8]] = float(p.get("value", 0) or 0)
    return out


def qkey(d):
    y, m = int(d[:4]), int(d[4:6])
    return f"{y}T{(m - 1) // 3 + 1}"


def wkey(d):
    day = dt.date(int(d[:4]), int(d[4:6]), int(d[6:8]))
    monday = day - dt.timedelta(days=day.weekday())
    return monday.isoformat()


def agg(s, key):
    out = defaultdict(lambda: [0.0, 0.0])
    for d, (v, n) in s.items():
        k = key(d)
        out[k][0] += v
        out[k][1] += n
    return out


def agg_tone(tone, weights, key):
    num, den = defaultdict(float), defaultdict(float)
    for d, t in tone.items():
        w = weights.get(d, (0, 0))[0] or 0.0
        if w <= 0:
            continue
        num[key(d)] += t * w
        den[key(d)] += w
    return {k: num[k] / den[k] for k in num if den[k] > 0}


def pct(vals, p):
    v = sorted(vals)
    if not v:
        return 0.0
    i = (len(v) - 1) * p
    lo, hi = int(i), min(int(i) + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (i - lo)


def scaler(vals):
    lo, hi = pct(vals, 0.10), pct(vals, 0.90)
    span = (hi - lo) or 1.0
    return lambda x: max(0.0, min(100.0, 10 + 80 * (x - lo) / span)), {"p10": lo, "p90": hi}


def main():
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    end = now.strftime("%Y%m%d%H%M%S")
    long = {"startdatetime": START, "enddatetime": end}
    base = f"{SN} {ECO}"
    raw = {
        "eco": series(call(base, "timelinevolraw", **long)),
        "risk": series(call(f"{SN} {RISK}", "timelinevolraw", **long)),
        "cred": series(call(f"{SN} {CRED}", "timelinevolraw", **long)),
        "inv": series(call(f"{SN} {INV}", "timelinevolraw", **long)),
        "mkt": series(call(f"{SN} {MKT}", "timelinevolraw", **long)),
        "opp": series(call(f"{SN} {OPP}", "timelinevolraw", **long)),
    }
    tone = tone_series(call(base, "timelinetone", **long))
    if not raw["eco"]:
        log.append("Échec : pas de série de base, fichier non modifié.")
        print("\n".join(log))
        sys.exit(1)

    def ratios(key):
        A = {k: agg(raw[k], key) for k in raw}
        T = agg_tone(tone, raw["eco"], key)
        rows = {}
        for k, (v_eco, n_eco) in A["eco"].items():
            if v_eco < 5:
                continue
            rows[k] = {
                "articles": int(v_eco),
                "tone": T.get(k),
                "C": A["risk"][k][0] / v_eco,
                "I": A["cred"][k][0] / v_eco,
                "E": A["inv"][k][0] / (n_eco or 1) * 1e6,  # articles des médias investisseurs par million d'articles GDELT
                "M": A["mkt"][k][0] / v_eco,
                "O": A["opp"][k][0] / v_eco,
            }
        return rows

    qr = ratios(qkey)
    cur_q = qkey(now.strftime("%Y%m%d"))
    qs = sorted(qr)
    complete = [q for q in qs if q != cur_q]
    scal, bounds = {}, {}
    for dim in ["C", "I", "E", "M", "O"]:
        scal[dim], bounds[dim] = scaler([qr[q][dim] for q in complete])
    scal["T"], bounds["T"] = scaler([-(qr[q]["tone"] or 0) for q in complete if qr[q]["tone"] is not None])

    def score(row):
        s = {d: round(scal[d](row[d]), 1) for d in ["C", "I", "E", "M", "O"]}
        s["T"] = round(scal["T"](-(row["tone"] or 0)), 1)
        s["IRNP"] = round(0.30 * s["T"] + 0.25 * s["C"] + 0.20 * s["I"] + 0.15 * s["E"] + 0.10 * s["M"], 1)
        return s

    quarters = [{"q": q, "partial": q == cur_q, "articles": qr[q]["articles"],
                 "tone": round(qr[q]["tone"], 2) if qr[q]["tone"] is not None else None, **score(qr[q])} for q in qs]

    wr = ratios(wkey)
    weeks = [{"week": w, "articles": wr[w]["articles"], **score(wr[w])} for w in sorted(wr)[-27:-1]]

    # Nature du récit : 30 derniers jours contre les 30 précédents
    frames = []
    for name, q in FRAMES.items():
        qq = f"{SN} {q}" + (f" {ECO}" if name in POLITICAL else "")
        s = series(call(qq, "timelinevolraw", timespan="60d"))
        t = tone_series(call(qq, "timelinetone", timespan="30d")) if name in ("Dette et restructuration", "Politique et institutions", "Hydrocarbures et énergie", "Investissement et croissance") else {}
        days = sorted(s)
        last = sum(s[d][0] for d in days[-30:])
        prev = sum(s[d][0] for d in days[-60:-30])
        tv = [v for v in t.values()]
        frames.append({"name": name, "last30": int(last), "prev30": int(prev),
                       "tone": round(sum(tv) / len(tv), 2) if tv else None})
    tot = sum(f["last30"] for f in frames) or 1
    totp = sum(f["prev30"] for f in frames) or 1
    for f in frames:
        f["share"] = round(100 * f["last30"] / tot, 1)
        f["share_prev"] = round(100 * f["prev30"] / totp, 1)

    eco60 = series(call(base, "timelinevolraw", timespan="60d"))
    d_all = sorted(tone)
    tone_last = sum(tone[d] for d in d_all[-30:]) / len(d_all[-30:]) if d_all else None
    tone_prev = sum(tone[d] for d in d_all[-60:-30]) / len(d_all[-60:-30]) if len(d_all) > 30 else None

    arts = call(base, "artlist", timespan="7d", maxrecords="75", sort="datedesc") or {}
    articles = [{"title": a.get("title", "")[:220], "url": a.get("url"), "domain": a.get("domain"),
                 "date": a.get("seendate"), "lang": a.get("language"), "country": a.get("sourcecountry")}
                for a in arts.get("articles", []) if a.get("url")]
    inv = call(f"{SN} {INV}", "artlist", timespan="30d", maxrecords="30", sort="datedesc") or {}
    articles_inv = [{"title": a.get("title", "")[:220], "url": a.get("url"), "domain": a.get("domain"),
                     "date": a.get("seendate")} for a in inv.get("articles", []) if a.get("url")]

    out = {
        "generated": now.strftime("%Y-%m-%dT%H:%MZ"),
        "source": "GDELT DOC 2.0 API (https://api.gdeltproject.org/api/v2/doc/doc)",
        "weights": {"T": 0.30, "C": 0.25, "I": 0.20, "E": 0.15, "M": 0.10},
        "queries": {"base": base, "risk": RISK, "cred": CRED, "inv": INV, "mkt": MKT, "opp": OPP, "frames": FRAMES},
        "bounds": bounds,
        "quarters": quarters,
        "weeks": weeks,
        "narrative": {"frames": frames, "tone_last30": tone_last, "tone_prev30": tone_prev,
                      "volume_last30": int(sum(eco60[d][0] for d in sorted(eco60)[-30:])) if eco60 else None},
        "articles": articles,
        "articles_investors": articles_inv,
        "log": log[-40:],
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(f"OK : {len(quarters)} trimestres, {len(weeks)} semaines, {len(articles)} articles. Journal :")
    print("\n".join(log))


if __name__ == "__main__":
    main()
