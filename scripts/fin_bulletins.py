#!/usr/bin/env python3
"""Construit les données « Finances publiques » du baromètre à partir des bulletins statistiques trimestriels d'UMOA-Titres.

Entrées (extraites par scripts/umoa_bulletins_extraire.py) :
  data/umoa/emissions_umoa.csv          toutes les émissions par adjudication des 8 États (date, maturité, montants, taux)
  data/umoa/eurobonds_fin_trimestre.csv rendements des eurobonds de la zone en fin de trimestre
  data/adjudications_senegal.csv        lignes saisies à la main après le dernier bulletin (conservées)
Sorties :
  data/adjudications_senegal.csv        une ligne par titre émis par le Sénégal
  data/prime_risque_senegal.csv         écart de rendement Sénégal − Côte d'Ivoire (marché régional, mensuel ; eurobonds en dollars, trimestriel)

Les bons (BAT, 12 mois au plus) sont cotés en taux d'escompte : on les convertit en rendement,
r = t / (1 − t × j / 360), j = durée en jours, pour les comparer aux obligations (déjà en rendement).
"""
import csv, os, collections
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
SRC = 'Bulletin statistique UMOA-Titres'


def rendement(taux, mois):
    if mois > 12:
        return taux
    j = 364 if mois == 12 else round(mois * 365 / 12)
    return round(100 * (taux / 100) / (1 - taux / 100 * j / 360), 3)


def bucket(m):
    return 'court' if m <= 12 else '3 ans' if m <= 48 else '5 ans' if m <= 72 else '7 ans et +'


em = list(csv.DictReader(open(os.path.join(D, 'umoa', 'emissions_umoa.csv'))))
for r in em:
    for k in ('maturite_mois', 'annonce', 'soumis', 'mobilise', 'taux_marginal', 'taux_moyen'):
        r[k] = float(r[k])
# lignes complémentaires (annoncé = soumis = mobilisé, en plus d'une ligne compétitive pour la même date et maturité)
grp = collections.defaultdict(list)
for r in em:
    grp[(r['pays'], r['date'], r['maturite_txt'])].append(r)
for g in grp.values():
    for r in g:
        r['compl'] = len(g) > 1 and r['annonce'] == r['soumis'] == r['mobilise']

# 1. Adjudications du Sénégal, une ligne par titre (date × maturité)
last_b = max(r['date'] for r in em if r['pays'] == 'SEN')
first_b = min(r['date'] for r in em if r['pays'] == 'SEN')
auc = collections.defaultdict(lambda: {'off': 0.0, 'soum_c': 0.0})
for r in em:
    if r['pays'] == 'SEN' and not r['compl']:
        auc[r['date']]['off'] += r['annonce']; auc[r['date']]['soum_c'] += r['soumis']
rows = []
for (p, d, mt), g in sorted(grp.items(), key=lambda x: (x[0][1], x[0][0], x[1][0]['maturite_mois'])):
    if p != 'SEN':
        continue
    m = g[0]['maturite_mois']
    mob = sum(r['mobilise'] for r in g)
    w = [(r['mobilise'], rendement(r['taux_moyen'], m)) for r in g if r['mobilise'] > 0 and r['taux_moyen'] > 0]
    y = round(sum(a * b for a, b in w) / sum(a for a, _ in w), 3) if w else ''
    A = auc[d]
    rows.append([d, 'BAT' if m <= 12 else 'OAT', int(m), '', y, round(sum(r['soumis'] for r in g), 2), round(mob, 2),
                 round(A['off'], 2), round(100 * A['soum_c'] / A['off'], 2) if A['off'] else '', f"{SRC} {g[0]['bulletin']}"])
p = os.path.join(D, 'adjudications_senegal.csv')
old = list(csv.reader(open(p)))
hdr, keep = old[0], [r for r in old[1:] if r[0] > last_b or r[0] < '2023-01-01']
allr = sorted(keep + [[str(x) for x in r] for r in rows], key=lambda r: (r[0], int(r[2])))
with open(p, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(hdr); w.writerows(allr)
print(f'adjudications_senegal.csv : {len(rows)} lignes issues des bulletins (jusqu\'au {last_b}) + {len(keep)} conservées')

# 2. Prime de risque sur le marché régional : moyenne mensuelle pondérée par maturité, Sénégal − Côte d'Ivoire
acc = collections.defaultdict(lambda: [0.0, 0.0])
for r in em:
    if r['pays'] in ('SEN', 'CIV') and r['mobilise'] > 0 and r['taux_moyen'] > 0:
        k = (r['pays'], r['date'][:7], bucket(r['maturite_mois']))
        acc[k][0] += r['mobilise']; acc[k][1] += r['mobilise'] * rendement(r['taux_moyen'], r['maturite_mois'])
out = [['periode', 'marche', 'maturite', 'senegal_pct', 'cote_ivoire_pct', 'ecart_points']]
for (pays, mo, b), (wsum, ysum) in sorted(acc.items()):
    if pays != 'SEN' or ('CIV', mo, b) not in acc:
        continue
    s = ysum / wsum; c = acc[('CIV', mo, b)][1] / acc[('CIV', mo, b)][0]
    out.append([mo, 'regional', b, round(s, 3), round(c, 3), round(s - c, 3)])
# 3. Eurobonds en dollars, fin de trimestre : moyenne des rendements Sénégal − Côte d'Ivoire
eb = list(csv.DictReader(open(os.path.join(D, 'umoa', 'eurobonds_fin_trimestre.csv'))))
for d in sorted({r['date'] for r in eb}):
    s = [float(r['rendement']) for r in eb if r['date'] == d and r['pays'] == 'SEN' and r['devise'] == 'US Dollar']
    c = [float(r['rendement']) for r in eb if r['date'] == d and r['pays'] == 'CIV' and r['devise'] == 'US Dollar']
    if s and c:
        out.append([d, 'eurobonds_usd', 'toutes', round(sum(s) / len(s), 3), round(sum(c) / len(c), 3), round(sum(s) / len(s) - sum(c) / len(c), 3)])
with open(os.path.join(D, 'prime_risque_senegal.csv'), 'w', newline='') as f:
    csv.writer(f).writerows(out)
print(f'prime_risque_senegal.csv : {len(out) - 1} lignes')
