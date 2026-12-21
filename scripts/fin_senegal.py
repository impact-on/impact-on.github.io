#!/usr/bin/env python3
"""Suivi des financements de l'État du Sénégal sur le marché régional (UMOA-Titres).

Source : fiches « émission » publiques de umoatitres.org (résultats des adjudications),
découvertes par le plan du site (sitemap). Respect du robots.txt : seules les pages
/emission/ et les sitemaps sont lus, avec 10 s entre deux requêtes (crawl-delay).

  python3 scripts/fin_senegal.py fetch --budget 40     # lit les nouvelles fiches
  python3 scripts/fin_senegal.py build                 # produit data/finances_senegal.json
  python3 scripts/fin_senegal.py test URL [URL...]     # affiche l'extraction d'une fiche
"""
import json, re, sys, time, html, datetime as dt, urllib.request, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'data', 'cache', 'umoa_pages.json')
OUT = os.path.join(ROOT, 'data', 'finances_senegal.json')
SITEMAP = 'https://umoatitres.org/sitemap_index.xml'
UA = 'ImpactON-barometre/1.0 (+https://impact-on.github.io/risque-narratif/)'
DELAY = 10
START = dt.date(2022, 1, 1)

MOIS = {m: i + 1 for i, m in enumerate(['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet',
                                         'août', 'septembre', 'octobre', 'novembre', 'décembre'])}
MOIS['fevrier'] = 2; MOIS['aout'] = 8; MOIS['decembre'] = 12

# Notations souveraines (indice de crans : plus haut = plus mauvais). Mises à jour à la main.
RATINGS = {
    'Moody\'s': [('2022-01-01', 'Ba3'), ('2024-10-04', 'B1'), ('2025-02-21', 'B3'), ('2025-10-10', 'Caa1'),
                 ('2026-08-28', 'Caa2'), ('2026-10-30', 'Ca')],
    'S&P': [('2022-01-01', 'B+'), ('2025-02-28', 'B'), ('2025-07-14', 'B-'), ('2025-11-14', 'CCC+'),
            ('2026-09-04', 'CCC-')],
}

_last = [0.0]


def get(url):
    wait = DELAY - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'fr'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode('utf-8', 'replace')
    finally:
        _last[0] = time.time()


def lines_of(page):
    page = re.sub(r'(?is)<(script|style|noscript|svg)[^>]*>.*?</\1>', ' ', page)
    m = re.search(r'(?is)<main[^>]*>(.*)</main>', page) or re.search(r'(?is)<body[^>]*>(.*)</body>', page)
    page = m.group(1) if m else page
    page = re.sub(r'(?i)<br\s*/?>|</?(p|div|li|tr|td|th|h\d|span|section|article|dt|dd|strong|b|label)[^>]*>', '\n', page)
    page = re.sub(r'<[^>]+>', ' ', page)
    page = html.unescape(page).replace('\u00a0', ' ').replace('\u202f', ' ')
    out = []
    for l in page.split('\n'):
        l = re.sub(r'\s+', ' ', l).strip(' :')
        if l:
            out.append(l)
    return out


def num(s):
    """'10 200,00 Millions' -> 10200.0 ; '6.30%' -> 6.3 ; 'Multiple' -> None"""
    m = re.search(r'-?\d[\d ]*(?:[.,]\d+)?', s)
    if not m:
        return None
    t = m.group(0).replace(' ', '')
    if ',' in t:
        t = t.replace('.', '').replace(',', '.')
    try:
        return float(t)
    except ValueError:
        return None


def fdate(s):
    m = re.search(r'(\d{1,2})/(\d{1,2})/(\d{4})', s)
    if m:
        return dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
    m = re.search(r'(\d{1,2})(?:er)?\s+([a-zéû]+)\s+(\d{4})', s.lower())
    if m and m.group(2) in MOIS:
        return dt.date(int(m.group(3)), MOIS[m.group(2)], int(m.group(1)))
    return None


def val_after(L, i, want=num, span=3):
    """Valeur portée sur la ligne du libellé (après « : ») ou sur l'une des lignes suivantes."""
    head = L[i]
    for lab in (':',):
        if lab in head:
            v = want(head.split(lab, 1)[1])
            if v is not None:
                return v
    for j in range(i + 1, min(i + 1 + span, len(L))):
        v = want(L[j])
        if v is not None:
            return v
        if want is num and re.search(r'[a-z]{4,}', L[j].lower()) and not re.search(r'\d', L[j]):
            # ligne de texte sans chiffre (par ex. « Multiple ») : pas de valeur numérique
            return None
    return None


def find(L, label, start=0, end=None):
    end = len(L) if end is None else end
    lab = label.lower()
    return [i for i in range(start, end) if L[i].lower().startswith(lab)]


def parse(page, url):
    L = lines_of(page)
    r = {'url': url}
    i = find(L, "date de l'opération") or find(L, 'date de l’opération')
    r['date'] = fdate(L[i[0]] + ' ' + ' '.join(L[i[0] + 1:i[0] + 3])).isoformat() if i else None
    if not r['date']:
        m = re.search(r'du-(\d{2})-(\d{2})-(\d{4})', url)
        r['date'] = f'{m.group(3)}-{m.group(2)}-{m.group(1)}' if m else None
    i = find(L, 'date de valeur')
    dv = fdate(L[i[0]] + ' ' + ' '.join(L[i[0] + 1:i[0] + 3])) if i else None
    i = find(L, 'montant mis en adjudication')
    off = val_after(L, i[0]) if i else None
    if off is not None and off > 10_000_000:      # exprimé en FCFA plutôt qu'en millions
        off = off / 1e6
    r['offert'] = off
    # Instruments : un bloc « Échéance » par tranche, dans l'ordre de la page
    ech = [fdate(L[k] + ' ' + ' '.join(L[k + 1:k + 3])) for k in find(L, 'échéance')]
    cpn = [val_after(L, k) for k in find(L, "taux d'intérêt") + find(L, 'taux d’intérêt')]
    blocks = find(L, 'montant global des soumissions')
    tr = []
    for n, b in enumerate(blocks):
        e = blocks[n + 1] if n + 1 < len(blocks) else len(L)
        g = lambda lab: (lambda k: val_after(L, k[0]) if k else None)(find(L, lab, b, e))
        t = {'soum': val_after(L, b), 'rdt': g('rendement moyen pondéré'), 'retenu': g('soumissions retenues'),
             'couv': g('taux de couverture'), 'n': g('nombre de soumissions')}
        if n < len(ech) and ech[n] and (dv or r['date']):
            base = dv or dt.date.fromisoformat(r['date'])
            t['ans'] = round((ech[n] - base).days / 365.25, 2)
        if n < len(cpn):
            t['cpn'] = cpn[n]
        tr.append(t)
    r['tranches'] = tr
    r['ok'] = bool(r['date'] and tr and any(t.get('rdt') for t in tr))
    return r, L


def senegal_urls():
    idx = get(SITEMAP)
    maps = [u for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', idx) if '/emission-sitemap' in u]
    urls = []
    for sm in maps:
        x = get(sm)
        for u in re.findall(r'<loc>\s*([^<\s]+)\s*</loc>', x):
            if '/emission/' not in u or 'senegal' not in u or 'rachat' in u:
                continue
            m = re.search(r'du-(\d{2})-(\d{2})-(\d{4})/?$', u)
            if m and dt.date(int(m.group(3)), int(m.group(2)), int(m.group(1))) >= START:
                urls.append(u)
    return sorted(set(urls))


def load_cache():
    try:
        return json.load(open(CACHE))
    except Exception:
        return {}


def fetch(budget_min):
    t0 = time.time()
    cache = load_cache()
    urls = senegal_urls()
    todo = [u for u in urls if u not in cache or (not cache[u].get('ok') and cache[u].get('tries', 0) < 3)]
    print(f'{len(urls)} fiches Sénégal depuis 2022, {len(todo)} à lire', flush=True)
    done = 0
    for u in todo:
        if time.time() - t0 > budget_min * 60:
            print('Budget atteint, la suite au prochain passage', flush=True)
            break
        try:
            r, _ = parse(get(u), u)
        except Exception as e:
            r = {'url': u, 'ok': False, 'err': str(e)[:200]}
        r['tries'] = cache.get(u, {}).get('tries', 0) + 1
        cache[u] = r
        done += 1
        print(('OK  ' if r.get('ok') else 'KO  ') + u.rsplit('/', 2)[-2], flush=True)
        if done % 10 == 0:
            save_cache(cache)
    save_cache(cache)
    print(f'{done} fiches lues ; {sum(1 for v in cache.values() if v.get("ok"))} exploitables au total')


def save_cache(c):
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(c, open(CACHE, 'w'), ensure_ascii=False, indent=0, sort_keys=True)


def bucket(a):
    if a is None:
        return None
    return 'court' if a <= 1.1 else '3' if a <= 3.6 else '5' if a <= 5.6 else '7'


def build():
    cache = load_cache()
    adj = sorted((v for v in cache.values() if v.get('ok')), key=lambda v: v['date'])
    months = {}
    for a in adj:
        m = a['date'][:7]
        M = months.setdefault(m, {'m': m, 'n': 0, 'offert': 0.0, 'soum': 0.0, 'retenu': 0.0, '_r': {}, '_w': 0.0, '_rw': 0.0})
        M['n'] += 1
        M['offert'] += a.get('offert') or 0
        for t in a['tranches']:
            s, rt, y = t.get('soum') or 0, t.get('retenu') or 0, t.get('rdt')
            M['soum'] += s; M['retenu'] += rt
            if y and rt:
                M['_w'] += rt; M['_rw'] += rt * y
                b = bucket(t.get('ans'))
                if b:
                    R = M['_r'].setdefault(b, [0.0, 0.0]); R[0] += rt; R[1] += rt * y
    out = []
    for m in sorted(months):
        M = months[m]
        out.append({'m': m, 'n': M['n'], 'offert': round(M['offert'], 1), 'soum': round(M['soum'], 1),
                    'retenu': round(M['retenu'], 1),
                    'couv': round(100 * M['soum'] / M['offert'], 1) if M['offert'] else None,
                    'rdt': round(M['_rw'] / M['_w'], 3) if M['_w'] else None,
                    'rb': {b: round(v[1] / v[0], 3) for b, v in M['_r'].items() if v[0]}})
    last = adj[-12:][::-1]
    data = {'generated': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),
            'source': 'UMOA-Titres, résultats des adjudications du Trésor du Sénégal (umoatitres.org)',
            'n_adj': len(adj), 'months': out, 'ratings': RATINGS,
            'last': [{'date': a['date'], 'url': a['url'], 'offert': a.get('offert'),
                      'tr': [{k: t.get(k) for k in ('ans', 'cpn', 'rdt', 'soum', 'retenu', 'couv')} for t in a['tranches']]}
                     for a in last]}
    json.dump(data, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(f'{len(adj)} adjudications, {len(out)} mois -> {OUT}')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'build'
    if cmd == 'fetch':
        b = float(sys.argv[sys.argv.index('--budget') + 1]) if '--budget' in sys.argv else 40
        fetch(b)
    elif cmd == 'build':
        build()
    elif cmd == 'test':
        for u in sys.argv[2:]:
            r, L = parse(get(u), u)
            print('=' * 30, u)
            for k, l in enumerate(L):
                if 40 < k < 260:
                    print(f'{k:4d} | {l[:110]}')
            print(json.dumps(r, ensure_ascii=False, indent=1))
