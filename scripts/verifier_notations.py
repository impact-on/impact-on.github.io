#!/usr/bin/env python3
"""Contrôle data/panel/notations_pays.csv avant publication. Aucun accès réseau.

  python3 scripts/verifier_notations.py            # erreurs (code 1) et trous probables (avertissements)

Pour ajouter une décision : une ligne « pays,date,agence,note_avant,note_apres,type », relevée sur le communiqué
de l'agence ou du ministère, puis relancer ce contrôle. Seuls les abaissements et relèvements y figurent.
"""
import csv, datetime as dt, os, sys

F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "panel", "notations_pays.csv")
SP = "AAA AA+ AA AA- A+ A A- BBB+ BBB BBB- BB+ BB BB- B+ B B- CCC+ CCC CCC- CC C".split()
MO = "Aaa Aa1 Aa2 Aa3 A1 A2 A3 Baa1 Baa2 Baa3 Ba1 Ba2 Ba3 B1 B2 B3 Caa1 Caa2 Caa3 Ca C".split()


def cran(agence, note):
    if agence != "Moody's" and note in ("SD", "RD", "D"):
        return len(SP)
    L = MO if agence == "Moody's" else SP
    return L.index(note) if note in L else None


def controler(rows):
    err, trous, prec = [], [], {}
    for r in sorted(rows, key=lambda r: (r["pays"], r["agence"], r["date"])):
        ici = f"{r['pays']} {r['agence']} {r['date']}"
        try:
            if dt.date.fromisoformat(r["date"]) > dt.date.today():
                err.append(f"{ici} : date dans le futur")
        except ValueError:
            err.append(f"{ici} : date illisible")
        a, b = cran(r["agence"], r["note_avant"]), cran(r["agence"], r["note_apres"])
        if r["agence"] not in ("S&P", "Moody's", "Fitch") or a is None or b is None:
            err.append(f"{ici} : agence ou note inconnue")
        elif r["type"] != ("abaissement" if b > a else "relevement" if b < a else None):
            err.append(f"{ici} : {r['note_avant']} → {r['note_apres']} n'est pas un {r['type']}")
        k = (r["pays"], r["agence"])
        if k in prec and prec[k][1] != r["note_avant"]:
            trous.append(f"{ici} : part de {r['note_avant']}, mais la dernière note connue est {prec[k][1]} "
                         f"({prec[k][0]}) : décision manquante entre les deux ?")
        prec[k] = (r["date"], r["note_apres"])
    return err, trous


if __name__ == "__main__":
    with open(F, encoding="utf-8", newline="") as f:
        R = list(csv.DictReader(f))
    e, t = controler(R)
    for x in e:
        print("ERREUR", x)
    for x in t:
        print("À VÉRIFIER", x)
    print(f"{len(R)} décisions, {len({r['pays'] for r in R})} pays, {len(e)} erreurs, {len(t)} trous probables")
    sys.exit(1 if e else 0)
