#!/usr/bin/env python3
"""Fabrique les fichiers téléchargeables de l'onglet « Données par pays » (data/ouvertes/), sans réseau.

  python3 scripts/jeu_donnees.py

Entrées : data/panel/tonalite_pays.csv et data/panel/notations_pays.csv. Données descriptives uniquement.
Sorties : tonalite_25_pays.csv, notations_25_pays.csv, barometre_25_pays.xlsx (avec notice FR et EN).
Bibliothèque standard uniquement.
"""
import csv, datetime as dt, os, statistics as st, zipfile
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, "data", "panel"), os.path.join(ROOT, "data", "ouvertes")
SEUIL = 1500        # articles par mois, en médiane : en dessous, couverture faible
NOTES_AU = "2026-12-23"   # à changer quand la liste des notations est complétée
NOMS = {
    "SEN": ("Sénégal", "Senegal"), "CIV": ("Côte d'Ivoire", "Côte d'Ivoire"), "GHA": ("Ghana", "Ghana"),
    "KEN": ("Kenya", "Kenya"), "NGA": ("Nigeria", "Nigeria"), "EGY": ("Égypte", "Egypt"), "ZMB": ("Zambie", "Zambia"),
    "AGO": ("Angola", "Angola"), "ZAF": ("Afrique du Sud", "South Africa"), "MAR": ("Maroc", "Morocco"),
    "TUN": ("Tunisie", "Tunisia"), "CMR": ("Cameroun", "Cameroon"), "GAB": ("Gabon", "Gabon"),
    "COG": ("Congo", "Congo (Rep.)"), "BEN": ("Bénin", "Benin"), "BFA": ("Burkina Faso", "Burkina Faso"),
    "TGO": ("Togo", "Togo"), "NAM": ("Namibie", "Namibia"), "BWA": ("Botswana", "Botswana"),
    "MOZ": ("Mozambique", "Mozambique"), "RWA": ("Rwanda", "Rwanda"), "UGA": ("Ouganda", "Uganda"),
    "ETH": ("Éthiopie", "Ethiopia"), "TZA": ("Tanzanie", "Tanzania"), "MUS": ("Maurice", "Mauritius"),
}
C_T = ["code_pays", "pays", "country", "mois", "articles", "ton_gdelt", "indice_tonalite", "couverture_faible"]
C_N = ["code_pays", "pays", "country", "date", "agence", "note_avant", "note_apres", "sens"]


def lire(f):
    with open(os.path.join(SRC, f), encoding="utf-8", newline="") as h:
        return list(csv.DictReader(h))


def tables():
    par = {}
    for r in lire("tonalite_pays.csv"):
        par.setdefault(r["pays"], []).append((r["mois"], int(r["articles"]), float(r["ton"])))
    ordre = sorted(par, key=lambda c: NOMS[c][0].replace("É", "E"))
    T, P = [], []
    for c in ordre:
        a = sorted(par[c])
        v = [-t for _, _, t in a]
        mu, sd, med = st.mean(v), st.pstdev(v) or 1.0, st.median([n for _, n, _ in a])
        faible = "oui" if med < SEUIL else "non"
        P.append([c, *NOMS[c], a[0][0], a[-1][0], round(med), faible])
        T += [[c, *NOMS[c], m, n, t, round(50 + 15 * (-t - mu) / sd, 1), faible] for m, n, t in a]
    N = [[r["pays"], *NOMS[r["pays"]], r["date"], r["agence"], r["note_avant"], r["note_apres"], r["type"]]
         for r in lire("notations_pays.csv")]
    N.sort(key=lambda r: (ordre.index(r[0]), r[3], r[4]))
    return ordre, T, N, P


def ecrire_csv(nom, cols, rows):
    with open(os.path.join(OUT, nom), "w", encoding="utf-8-sig", newline="") as f:   # BOM : accents lus par Excel
        w = csv.writer(f, lineterminator="\n")
        w.writerow(cols)
        w.writerows(rows)


def lettre(i):
    s = ""
    while i >= 0:
        s, i = chr(65 + i % 26) + s, i // 26 - 1
    return s


def feuille(rows, larg, entete=True):
    x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">']
    x.append('<sheetViews><sheetView workbookViewId="0">' + ('<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>' if entete else "") + "</sheetView></sheetViews>")
    x.append("<cols>" + "".join(f'<col min="{i+1}" max="{i+1}" width="{w}" customWidth="1"/>' for i, w in enumerate(larg)) + "</cols><sheetData>")
    for n, r in enumerate(rows, 1):
        c = []
        for i, v in enumerate(r):
            ref = f"{lettre(i)}{n}"
            if v is None or v == "":
                continue
            if isinstance(v, dt.date):
                c.append(f'<c r="{ref}" s="{3 if v.day == 1 and entete != "jour" else 2}"><v>{(v - dt.date(1899, 12, 30)).days}</v></c>')
            elif isinstance(v, (int, float)):
                c.append(f'<c r="{ref}"><v>{v}</v></c>')
            else:
                s = 1 if n == 1 else 0 if entete else 4
                c.append(f'<c r="{ref}" t="inlineStr" s="{s}"><is><t xml:space="preserve">{escape(str(v))}</t></is></c>')
        x.append(f'<row r="{n}">' + "".join(c) + "</row>")
    x.append("</sheetData>")
    if entete:
        x.append(f'<autoFilter ref="A1:{lettre(len(rows[0]) - 1)}{len(rows)}"/>')
    return "".join(x) + "</worksheet>"


def ecrire_xlsx(nom, feuilles):
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    ct = "application/vnd.openxmlformats-officedocument.spreadsheetml."
    tete = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    n = range(1, len(feuilles) + 1)
    f = {
        "[Content_Types].xml": tete + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
            f'<Override PartName="/xl/workbook.xml" ContentType="{ct}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{ct}styles+xml"/>'
            + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="{ct}worksheet+xml"/>' for i in n) + "</Types>",
        "_rels/.rels": tete + f'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
        "xl/workbook.xml": tete + f'<workbook {ns} xmlns:r="{rel}"><sheets>' + "".join(f'<sheet name="{escape(t)}" sheetId="{i}" r:id="rId{i}"/>' for i, (t, *_) in zip(n, feuilles)) + "</sheets></workbook>",
        "xl/_rels/workbook.xml.rels": tete + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in n)
            + f'<Relationship Id="rId{len(feuilles) + 1}" Type="{rel}/styles" Target="styles.xml"/></Relationships>',
        "xl/styles.xml": tete + f'<styleSheet {ns}><numFmts count="2"><numFmt numFmtId="164" formatCode="yyyy\\-mm\\-dd"/><numFmt numFmtId="165" formatCode="yyyy\\-mm"/></numFmts>'
            '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/></font></fonts>'
            '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF0F4D3A"/><bgColor indexed="64"/></patternFill></fill></fills>'
            '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
            '<cellXfs count="5"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
            '<xf numFmtId="164" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/><xf numFmtId="165" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
            '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf></cellXfs></styleSheet>',
    }
    for i, (_, rows, larg, ent) in zip(n, feuilles):
        f[f"xl/worksheets/sheet{i}.xml"] = feuille(rows, larg, ent)
    with zipfile.ZipFile(os.path.join(OUT, nom), "w", zipfile.ZIP_DEFLATED) as z:
        for p, t in f.items():       # date fixe : le fichier ne change que si les données changent
            z.writestr(zipfile.ZipInfo(p, (2026, 1, 1, 0, 0, 0)), t.encode("utf-8"), zipfile.ZIP_DEFLATED)


def notice(der):
    fr = [["Rubrique", "Contenu"],
          ["Contenu", f"Presse en ligne sur l'économie de 25 pays africains, par mois, de janvier 2022 à {der}, et changements de note souveraine depuis 2022."],
          ["Feuille tonalite", "Une ligne par pays et par mois."],
          ["Feuilles indice et articles", "Les mêmes données en tableau croisé : un mois par ligne, un pays par colonne. Pratique pour un graphique."],
          ["Feuille notations", "Une ligne par abaissement ou relèvement de note (S&P, Moody's, Fitch)."],
          ["Feuille pays", "Codes, période couverte, médiane d'articles par mois et niveau de couverture."],
          ["articles", "Nombre d'articles du mois recensés par GDELT sur l'économie du pays."],
          ["ton_gdelt", "Moyenne simple des tonalités quotidiennes calculées par GDELT. Négatif : ton défavorable."],
          ["indice_tonalite", "50 + 15 × écart à la moyenne du pays / écart-type, signe inversé. 50 : mois normal pour ce pays ; plus haut : presse plus négative. À comparer dans le temps pour un même pays. Recalculé chaque mois, les valeurs passées peuvent donc bouger légèrement."],
          ["couverture_faible", "oui : moins de 1 500 articles par mois en médiane. La tonalité d'un mois peut y dépendre de quelques articles."],
          ["Limite : volume", "Le volume dépend aussi de GDELT, dont le recensement a fortement baissé depuis septembre 2026. Une baisse du nombre d'articles n'est pas toujours une baisse d'intérêt de la presse."],
          ["Limite : notations", f"Liste arrêtée au {NOTES_AU}, relevée dans des sources secondaires et pas encore vérifiée décision par décision sur les communiqués des agences. Elle peut être incomplète. Un pays absent n'a pas de changement relevé."],
          ["Usage", "Données descriptives : elles ne prédisent pas les décisions des agences."],
          ["Sources", "GDELT DOC 2.0 (https://www.gdeltproject.org/) ; S&P, Moody's et Fitch pour les notes."],
          ["Citation", "Impact ON × Cabinet GAC, Baromètre du risque narratif, données par pays, https://impact-on.github.io/risque-narratif/"]]
    en = [["Item", "Content"],
          ["Content", f"Online press coverage of 25 African economies, monthly, from January 2022 to {der}, and sovereign rating changes since 2022."],
          ["Sheet tonalite", "One row per country and month."],
          ["Sheets indice and articles", "The same data as a cross table: one month per row, one country per column. Handy for charts."],
          ["Sheet notations", "One row per rating downgrade (abaissement) or upgrade (relevement) by S&P, Moody's or Fitch."],
          ["Sheet pays", "Codes, period covered, median articles per month and coverage level."],
          ["articles", "Number of articles that month indexed by GDELT on the country's economy."],
          ["ton_gdelt", "Simple average of GDELT's daily tone. Negative: unfavourable tone."],
          ["indice_tonalite", "50 + 15 × deviation from the country mean / standard deviation, sign reversed. 50: normal month for that country; higher: more negative press. Compare over time within one country. Recomputed monthly, so past values may move slightly."],
          ["couverture_faible", "Low coverage. oui (yes): fewer than 1,500 articles per month at the median. A month's tone may hinge on a few articles."],
          ["Limit: volume", "Volume also depends on GDELT, whose indexing has dropped sharply since September 2026. Fewer articles does not always mean less press interest."],
          ["Limit: ratings", f"List as of {NOTES_AU}, compiled from secondary sources and not yet checked decision by decision against agency releases. It may be incomplete. A country not listed has no change recorded."],
          ["Use", "Descriptive data: they do not predict agency decisions."],
          ["Sources", "GDELT DOC 2.0 (https://www.gdeltproject.org/); S&P, Moody's and Fitch for ratings."],
          ["Citation", "Impact ON × Cabinet GAC, Narrative risk barometer, country data, https://impact-on.github.io/en/risque-narratif/"]]
    return fr, en


def main():
    os.makedirs(OUT, exist_ok=True)
    ordre, T, N, P = tables()
    ecrire_csv("tonalite_25_pays.csv", C_T, T)
    ecrire_csv("notations_25_pays.csv", C_N, N)
    j = lambda m: dt.date.fromisoformat(m if len(m) == 10 else m + "-01")
    mois = sorted({r[3] for r in T})
    v = {(r[0], r[3]): r for r in T}
    croise = lambda k: [["mois"] + [NOMS[c][0] for c in ordre]] + [[j(m)] + [v[c, m][k] if (c, m) in v else None for c in ordre] for m in mois]
    fr, en = notice(mois[-1])
    larg = [10] + [14] * len(ordre)
    ecrire_xlsx("barometre_25_pays.xlsx", [
        ("Lisez-moi", fr, [28, 110], False), ("Read me", en, [28, 110], False),
        ("tonalite", [C_T] + [r[:3] + [j(r[3])] + r[4:] for r in T], [11, 16, 16, 10, 10, 11, 16, 18], True),
        ("indice", croise(6), larg, True), ("articles", croise(4), larg, True),
        ("notations", [C_N] + [r[:3] + [j(r[3])] + r[4:] for r in N], [11, 16, 16, 12, 11, 12, 12, 14], "jour"),
        ("pays", [["code_pays", "pays", "country", "debut", "fin", "articles_mediane", "couverture_faible"]] + P, [11, 16, 16, 10, 10, 17, 18], True)])
    print(f"Jeu de données : {len(P)} pays, {len(T)} lignes de tonalité, {len(N)} notations, jusqu'à {mois[-1]}")


if __name__ == "__main__":
    main()
