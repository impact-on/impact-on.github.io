#!/usr/bin/env python3
"""Suivi dans le temps du scan IRNP : archive des articles et journal quotidien de l'indice.

  python3 scripts/suivi.py maj        # après « scan_irnp.py build » : ajoute les nouveautés du jour
  python3 scripts/suivi.py amorcer    # une seule fois : reconstitue l'archive depuis l'historique git

Aucune requête réseau : le script relit data/cache et data/irnp_scan.json. Il ne calcule pas l'IRNP,
il recopie les valeurs publiées. Bibliothèque standard uniquement.

  data/suivi/articles.csv   un article par ligne (titre, lien, thèmes), jamais effacé
  data/suivi/journal.csv    une ligne par jour de scan : valeurs du trimestre en cours, couverture GDELT
  data/suivi/resume.json    chiffres lus par l'onglet Veille
"""
import csv, datetime as dt, json, os, subprocess, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scan_irnp import FKW, relevant, wkey

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(ROOT, "data", "suivi")
F_ART, F_JOU, F_RES = (os.path.join(DIR, f) for f in ("articles.csv", "journal.csv", "resume.json"))
C_ART = ["premiere_detection", "date", "domaine", "langue", "themes", "titre", "url"]
C_JOU = ["jour", "trimestre", "articles_trimestre", "T", "C", "I", "E", "M", "IRNP", "couverture_gdelt_pct"]


def lire(p):
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def ecrire(p, cols, rows):
    os.makedirs(DIR, exist_ok=True)
    with open(p + ".tmp", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    os.replace(p + ".tmp", p)


def themes(titre):
    t = " " + titre.lower() + " "
    return [f for f, k in FKW.items() if any(x in t for x in k)]


def couverture(charger, jour):
    """Articles recensés par GDELT (tous sujets) sur 30 jours, en % de la moyenne des 12 mois précédents."""
    v = {}
    for nom in sorted(charger.noms("hist_eco_")) + ["rec_eco"]:
        js = charger("data/cache/" + nom + ".json")
        for p in ((js or {}).get("data", {}).get("timeline") or [{}])[0].get("data", []):
            v[p["date"][:8]] = float(p.get("norm") or 0)
    fin = dt.date.fromisoformat(jour)
    somme = lambda a, b: sum(v.get((fin - dt.timedelta(days=i)).strftime("%Y%m%d"), 0) for i in range(a, b)) / (b - a)
    ref = somme(31, 396)
    return round(100 * somme(1, 31) / ref) if ref else ""


class Disque:
    def __call__(self, p):
        p = os.path.join(ROOT, p)
        return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None

    def noms(self, debut):
        return [f[:-5] for f in os.listdir(os.path.join(ROOT, "data", "cache")) if f.startswith(debut)]


class Commit:
    def __init__(self, c):
        self.c = c

    def _git(self, *a):
        r = subprocess.run(["git", "-C", ROOT, *a], capture_output=True)
        return r.stdout if r.returncode == 0 else None

    def __call__(self, p):
        r = self._git("show", f"{self.c}:{p}")
        return json.loads(r) if r else None

    def noms(self, debut):
        r = self._git("ls-tree", "--name-only", self.c, "data/cache/") or b""
        return [os.path.basename(x)[:-5] for x in r.decode().split() if os.path.basename(x).startswith(debut)]


def integrer(charger, art, jou):
    """Ajoute à l'archive (dict par URL) et au journal (dict par jour) le contenu d'un scan."""
    for nom in ("art_prev30", "art_30d"):
        js = charger(f"data/cache/{nom}.json")
        for a in ((js or {}).get("data") or {}).get("articles", []):
            url, titre = a.get("url") or "", " ".join((a.get("title") or "").split())
            if not url.startswith(("http://", "https://")) or url in art or not relevant(titre) or not a.get("seendate"):
                continue
            d = a["seendate"]
            art[url] = {"premiere_detection": js["fetched"][:10], "date": f"{d[:4]}-{d[4:6]}-{d[6:8]}",
                        "domaine": a.get("domain") or "", "langue": a.get("language") or "",
                        "themes": "|".join(themes(titre)), "titre": titre[:220], "url": url}
    s = charger("data/irnp_scan.json")
    if s and s.get("quarters"):
        q, j = s["quarters"][-1], s["generated"][:10]
        # le jour de référence est celui des données : un scan sans nouvelle collecte ne crée pas de ligne
        rec = charger("data/cache/rec_eco.json")
        if rec and rec["fetched"][:10] == j:
            jou[j] = {"jour": j, "trimestre": q["q"], "articles_trimestre": q["articles"],
                      **{k: q[k] for k in ("T", "C", "I", "E", "M", "IRNP")}, "couverture_gdelt_pct": couverture(charger, j)}


def enregistrer(art, jou):
    A = sorted(art.values(), key=lambda a: (a["date"], a["url"]))
    J = [jou[k] for k in sorted(jou)]
    ecrire(F_ART, C_ART, A)
    ecrire(F_JOU, C_JOU, J)
    sem, th = Counter(), {}
    for a in A:
        w = wkey(a["date"].replace("-", ""))
        sem[w] += 1
        th.setdefault(w, Counter()).update(t for t in a["themes"].split("|") if t)
    det = Counter(a["premiere_detection"] for a in A)
    semaines = []
    if sem:
        w, fin = dt.date.fromisoformat(min(sem)), dt.date.fromisoformat(max(sem))
        while w <= fin:     # une semaine sans article compte pour zéro
            k = w.isoformat()
            semaines.append({"semaine": k, "articles": sem[k], "themes": dict(th.get(k, {}))})
            w += dt.timedelta(days=7)
    dernier = J[-1]["jour"] if J else None
    res = {"dernier_scan": dernier, "total": len(A), "depuis": A[0]["date"] if A else None,
           "nouveaux": det.get(dernier, 0), "medias": len({a["domaine"] for a in A}),
           "couverture_gdelt_pct": J[-1]["couverture_gdelt_pct"] if J else None,
           "semaines": semaines[-52:],
           "journal": [{"jour": j["jour"], "trimestre": j["trimestre"], "IRNP": float(j["IRNP"])} for j in J[-120:]]}
    with open(F_RES, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"Archive : {len(A)} articles, {res['nouveaux']} nouveaux ; journal : {len(J)} jours ; "
          f"couverture GDELT : {res['couverture_gdelt_pct']} %")


def main(cmd):
    art = {a["url"]: a for a in lire(F_ART)}
    jou = {j["jour"]: j for j in lire(F_JOU)}
    if cmd == "amorcer":
        r = subprocess.check_output(["git", "-C", ROOT, "log", "--reverse", "--format=%h", "--", "data/irnp_scan.json"], text=True)
        for c in r.split():
            integrer(Commit(c), art, jou)
    integrer(Disque(), art, jou)
    enregistrer(art, jou)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("maj", "amorcer"):
        sys.exit(__doc__)
    main(sys.argv[1])
