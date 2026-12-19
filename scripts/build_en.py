# -*- coding: utf-8 -*-
"""Construit la version anglaise du baromètre (en/risque-narratif/index.html) à partir de la page française.
Usage : python3 scripts/build_en.py
Chaque chaîne à traduire doit être présente dans la page française : sinon le script s'arrête
et indique la chaîne à mettre à jour dans scripts/i18n_barometre.py.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from i18n_barometre import HEAD, BODY, JS, FRN, SECT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'risque-narratif', 'index.html')
DST = os.path.join(ROOT, 'en', 'risque-narratif', 'index.html')


def apply(txt, pairs, where):
    for fr, en in pairs:
        if fr not in txt:
            sys.exit(f'[{where}] chaîne introuvable : {fr[:90]!r}')
        txt = txt.replace(fr, en)
    return txt


s = open(SRC, encoding='utf-8').read()
i_body = s.index('<body>')
i_snap = s.index('<script id="snap"')
j_snap = s.index('</script>', i_snap) + len('</script>')
head, body, snap, js = s[:i_body], s[i_body:i_snap], s[i_snap:j_snap], s[j_snap:]

head = apply(head, HEAD, 'head')
body = apply(body, BODY, 'body')
# sélecteur de langue
body = body.replace('<a class="lang" href="https://impact-on.github.io/en/risque-narratif/" hreflang="en" lang="en">EN</a>',
                    '<a class="lang" href="https://impact-on.github.io/risque-narratif/" hreflang="fr" lang="fr">FR</a>')
js = apply(js, JS, 'js')
# secteurs
m = re.search(r"const EX=\[.*?\]\.map", js, re.S)
ex = m.group(0)
for fr, en in SECT.items():
    ex = ex.replace(f"['{fr}',", f"['{en}',")
js = js.replace(m.group(0), ex)
js = apply(js, [("sel:'Banques & assurances',fk:'Tous'", "sel:'Banking & insurance',fk:'All'")], 'js')
js = js.replace('function init(data){', 'const FRN=' + json.dumps(FRN, ensure_ascii=False) + ';\nfunction init(data){', 1)
# trimestres de l'instantané embarqué
snap = re.sub(r'"q":"(\d{4})T(\d)"', r'"q":"\1T\2"', snap)

out = head + body + snap + js
os.makedirs(os.path.dirname(DST), exist_ok=True)
open(DST, 'w', encoding='utf-8').write(out)

# contrôle : restes de français visibles (hors instantané de données)
chk = re.sub(r'<script id="snap".*?</script>', '', out, flags=re.S)
chk = re.sub(r'<style>.*?</style>', '', chk, flags=re.S)
sus = sorted(set(re.findall(r"[^<>`'\"]{0,30}\b(?:les|des|une|est|dans|pour|avec|sur le|trimestre|secteur[s]? |récit|à date)\b[^<>`'\"]{0,30}", chk)))
print('écrit', DST, len(out), 'octets')
for x in sus[:60]:
    print('  ?', x.strip())


# ---------------------------------------------------------------- autres pages
def build_simple(src, dst, pairs, extra=None):
    t = open(os.path.join(ROOT, src), encoding='utf-8').read()
    t = apply(t, pairs, src)
    if extra:
        t = extra(t)
    p = os.path.join(ROOT, dst)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(t)
    print('écrit', dst, len(t), 'octets')


from i18n_home import PAIRS as HOME
build_simple('index.html', 'en/index.html', HOME)

import i18n_obs
def _obs(t):
    t = t.replace('<head>', '<head>\n' + i18n_obs.BASE, 1)
    k = "<section class='onglet' id='tableau' role='tabpanel'>"
    assert k in t
    return t.replace(k, k + '\n' + i18n_obs.NOTICE, 1)
build_simple('observatoire-migration/index.html', 'en/observatoire-migration/index.html', i18n_obs.PAIRS, _obs)

import i18n_cout
def _cout(t):
    a = t.index('<main class="art">'); z = t.index('<section class="sh" id="partager"')
    t = t[:a] + i18n_cout.MAIN + '\n' + t[z:]
    return t.replace(i18n_cout.U_FR, i18n_cout.U_EN).replace(i18n_cout.T_FR, i18n_cout.T_EN)
build_simple('cout-risque-narratif/index.html', 'en/cout-risque-narratif/index.html', i18n_cout.PAIRS, _cout)
