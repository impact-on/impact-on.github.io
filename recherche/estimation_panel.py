#!/usr/bin/env python3
"""Panel pilote : la persistance d'un récit de crédibilité annonce-t-elle les abaissements de note ?

Données : recherche/panel/recit_mensuel.csv (GDELT, 8 pays, 2022-2026) et recherche/panel/notations_sp.csv (S&P).
Pour chaque pays et chaque thème (dette, crédibilité, politique, tonalité négative), la série mensuelle est
centrée-réduite à l'intérieur du pays (le récit est jugé par rapport à la normale du pays). On en tire :
  - intensité  : moyenne des 3 derniers mois
  - persistance: part des 6 derniers mois au-dessus de la normale du pays
  - CUSUM      : cumul des écarts au-dessus de la normale (k = 0,25 écart-type)
Cible : abaissement S&P dans les h mois suivants (t+1 … t+h), h = 3 et 6.
Placebo : relèvement S&P dans les h mois suivants (le récit négatif ne devrait pas l'annoncer).
Robustesse : « action négative » = abaissement ou perspective négative.
Inférence : logit groupé, écarts-types groupés par pays, et test de permutation qui décale dans le temps
la série de récit de chaque pays (garde l'autocorrélation et les différences entre pays).
"""
import os, numpy as np, pandas as pd, statsmodels.api as sm, warnings
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'panel')
R = pd.read_csv(os.path.join(D, 'recit_mensuel.csv'))
N = pd.read_csv(os.path.join(D, 'notations_sp.csv'))
R = R[R.mois <= '2026-11'].copy()
R['tonneg'] = -R.ton
THEMES = {'cred': ('part_cred', 'Crédibilité (dette cachée, audit)'), 'dette': ('part_dette', 'Dette, défaut, restructuration'),
          'pol': ('part_pol', 'Politique (élections, manifestations)'), 'ton': ('tonneg', 'Tonalité négative générale')}
N['mois'] = N.date.str[:7]


def events(kind):
    s = set()
    for _, r in N.iterrows():
        if (kind == 'down' and r.type == 'abaissement') or (kind == 'up' and r.type == 'relevement') or \
           (kind == 'neg' and r.type in ('abaissement', 'perspective_negative')):
            s.add((r.pays, r.mois))
    return s


def features(x, k=0.25):
    z = (x - np.nanmean(x)) / (np.nanstd(x) or 1)
    s = pd.Series(z)
    c = np.zeros(len(z)); a = 0.0
    for i, v in enumerate(z):
        a = max(0.0, a + (0 if np.isnan(v) else v) - k); c[i] = a
    return pd.DataFrame({'intensite': s.rolling(3, min_periods=2).mean().values,
                         'persistance': (s > 0).astype(float).rolling(6, min_periods=4).mean().values, 'cusum': c})


def panel(theme, shift=None):
    col = THEMES[theme][0]; out = []
    for c, g in R.groupby('pays'):
        g = g.sort_values('mois').reset_index(drop=True)
        x = g[col].values.astype(float)
        if shift is not None:
            x = np.roll(x, shift[c])
        f = features(x); f['pays'] = c; f['mois'] = g.mois.values
        out.append(f)
    return pd.concat(out, ignore_index=True)


def target(P, ev, h):
    y = np.full(len(P), np.nan)
    for c, g in P.groupby('pays'):
        ms = list(g.mois); idx = list(g.index)
        for j, i in enumerate(idx):
            if j + h < len(ms):
                y[i] = float(any((c, m) in ev for m in ms[j + 1:j + 1 + h]))
    return y


def fit(P, y, var):
    m = ~np.isnan(y) & P[var].notna().values
    X = P.loc[m, [var]]; X = (X - X.mean()) / X.std()
    try:
        r = sm.Logit(y[m], sm.add_constant(X)).fit(disp=0, cov_type='cluster', cov_kwds={'groups': pd.factorize(P.pays[m])[0]})
        return r.params[var], r.pvalues[var], roc_auc_score(y[m], P.loc[m, var])
    except Exception:
        return np.nan, np.nan, np.nan


rng = np.random.default_rng(42)
lens = R.groupby('pays').size().to_dict()


def perm_p(theme, ev, h, var, a0, B=200):
    al = []
    for _ in range(B):
        sh = {c: int(rng.integers(6, n - 5)) for c, n in lens.items()}
        P = panel(theme, sh); y = target(P, ev, h); m = ~np.isnan(y) & P[var].notna().values
        if len(set(y[m])) == 2:
            al.append(roc_auc_score(y[m], P.loc[m, var]))
    al = np.array(al)
    return (1 + (al >= a0).sum()) / (1 + len(al))


lines = []
L = lines.append
L(f'Panel : {R.pays.nunique()} pays, {len(R)} pays-mois ({R.mois.min()} à {R.mois.max()}).')
for kind, lab in [('down', 'ABAISSEMENT S&P'), ('neg', 'ACTION NÉGATIVE S&P (abaissement ou perspective négative)'), ('up', 'PLACEBO : RELÈVEMENT S&P')]:
    ev = events(kind)
    L('\n' + '=' * 100); L(f'{lab} — {len(ev)} événements')
    for h in (3, 6):
        L(f'\n-- dans les {h} mois suivants')
        L(f'{"thème":40s}{"indicateur":14s}{"coef.":>8s}{"p (pays)":>10s}{"AUC":>7s}{"p perm.":>9s}')
        for th in THEMES:
            P = panel(th); y = target(P, ev, h)
            for var in ('intensite', 'persistance', 'cusum'):
                b, p, a = fit(P, y, var)
                pp = perm_p(th, ev, h, var, a) if not np.isnan(a) else np.nan
                L(f'{THEMES[th][1]:40s}{var:14s}{b:+8.2f}{p:10.3f}{a:7.2f}{pp:9.3f}')
txt = '\n'.join(lines)
open(os.path.join(D, 'resultats_panel.txt'), 'w').write(txt)
print(txt)
