// Lecture des données de l'Observatoire au regard des Objectifs de développement durable (ODD).
(function () {
  const nf = (n, d) => Number(n).toLocaleString('fr-FR', { maximumFractionDigits: d || 0 });
  const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; };
  let qualite = null;
  fetch('data/base/metadonnees.json', { cache: 'no-cache' }).then((r) => (r.ok ? r.json() : null)).then((m) => { qualite = m && m.qualite; dash.draw('odd'); }).catch(() => {});

  dash.draw('odd', (box) => {
    const E = dash.data('evenements'), I = dash.data('indicateurs'), T = dash.data('temoignages');
    if (E.status !== 'ok' || I.status !== 'ok' || T.status !== 'ok') { box.textContent = 'Chargement…'; return; }
    const ind = (id) => I.data.find((r) => r.id === id);
    const val = (id) => { const r = ind(id); return r ? r.valeur : null; };
    const suivi = E.data.filter((e) => (e.date || '') >= '2026-11-01');
    const morts = suivi.reduce((s, e) => s + (Number(e.morts_disparus) || 0), 0);
    const jeunes = T.data.filter((t) => t.groupe === 'Jeune');
    const avec = (th) => jeunes.filter((t) => (t.themes || []).includes(th)).length;
    const partir = jeunes.filter((t) => t.intention_partir === 'Oui').length;
    const r25 = val('CF_RATIO_2025'), r26 = val('CF_RATIO_2026');
    const i25 = val('DNLT_INT_2025'), i26 = val('DNLT_INT_2026');
    const fem = val('DNLT_FEM_2026'), min = val('DNLT_MIN_2026');
    const cartes = [
      { n: 10, coul: '#DD1367', titre: 'Inégalités réduites', cible: 'Cible 10.7 : migrations sûres, ordonnées et régulières (indicateur 10.7.3 : décès et disparitions pendant la migration)',
        chiffres: [[nf(morts), 'morts ou disparus recensés depuis le 1er novembre 2026'], r26 !== null ? [nf(r26) + ' pour 100', 'décès pour 100 arrivées en 2026, jusqu’au ' + new Date(ind('CF_RATIO_2026').periode_fin + 'T12:00:00').toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' }) + (r25 !== null ? ' (' + nf(r25) + ' sur l’année 2025)' : '')] : null],
        lecture: 'L’indicateur 10.7.3 se dégrade : la traversée est plus meurtrière en 2026 qu’en 2025, et les drames de novembre (Lompoul, Bargny), postérieurs à ce ratio, alourdiront encore le bilan. Les voies légales, comme la migration circulaire vers l’Espagne, restent marginales face aux départs irréguliers.',
        source: 'Base de l’Observatoire ; Caminando Fronteras' },
      { n: 8, coul: '#A21942', titre: 'Travail décent et croissance', cible: 'Cibles 8.5 et 8.6 : plein emploi des jeunes ; réduire la part des jeunes sans emploi, études ni formation',
        chiffres: [[pct(avec('Manque d’emploi et d’avenir') || avec("Manque d'emploi et d'avenir"), jeunes.length) + ' %', 'des jeunes témoins citent le manque d’emploi et d’avenir'], [pct(partir, jeunes.length) + ' %', 'des jeunes témoins se disent prêts à (re)partir']],
        lecture: 'Le manque de perspectives d’emploi est le premier motif cité par les jeunes. Les indicateurs officiels sous-estiment le problème : ils mesurent mal le sous-emploi et l’informalité, qui concernent la majorité des actifs.',
        source: 'Témoignages recensés par l’Observatoire (' + jeunes.length + ' jeunes)' },
      { n: 14, coul: '#0A97D9', titre: 'Vie aquatique', cible: 'Cibles 14.4 et 14.b : pêche durable, lutte contre la pêche illicite, accès des petits pêcheurs aux ressources',
        chiffres: [[pct(avec('Crise de la pêche et de la mer'), jeunes.length) + ' %', 'des jeunes témoins évoquent la crise de la pêche']],
        lecture: 'Les principaux foyers de départ sont des communautés de pêche. La raréfaction de la ressource et la pression des flottes industrielles privent les jeunes pêcheurs de revenus et fournissent pirogues et capitaines aux réseaux.',
        source: 'Témoignages et événements recensés par l’Observatoire' },
      { n: 16, coul: '#00689D', titre: 'Paix, justice et institutions efficaces', cible: 'Cible 16.4 : réduire la criminalité organisée, dont le trafic de migrants',
        chiffres: [i26 !== null ? [nf(i26), 'candidats interpellés par la DNLT en 2026' + (i25 ? ' (' + (i26 >= i25 ? '+' : '') + pct(i26 - i25, i25) + ' % sur un an)' : '')] : null, val('DNLT_RES_2026') !== null ? [nf(val('DNLT_RES_2026')), 'réseaux de passeurs démantelés en 2026'] : null],
        lecture: 'La réponse répressive s’est nettement renforcée, sans faire baisser les départs : les arrivées aux Canaries restent en forte hausse en 2026. La défiance envers l’État, citée par une partie des jeunes, plaide pour associer répression des réseaux, protection des personnes et transparence des bilans.',
        source: 'Division nationale de lutte contre le trafic de migrants (DNLT)' },
      { n: 5, coul: '#FF3A21', titre: 'Égalité entre les sexes', cible: 'Cibles 5.1 et 5.2 : non-discrimination ; protection des femmes et des filles contre la violence et l’exploitation',
        chiffres: [fem !== null ? [nf(fem), 'femmes parmi les personnes interceptées en 2026' + (i26 ? ' (' + nf((100 * fem) / i26, 1) + ' %)' : '')] : null, min !== null ? [nf(min), 'mineurs parmi les personnes interceptées en 2026'] : null],
        lecture: 'Les départs restent très majoritairement masculins, mais des femmes et des mineurs figurent désormais parmi les personnes interceptées. Les femmes portent aussi la charge des disparitions : veuves, mères et épouses restent sans nouvelles et souvent sans soutien.',
        source: 'DNLT ; témoignages recensés par l’Observatoire' },
      { n: 17, coul: '#19486A', titre: 'Partenariats', cible: 'Cible 17.18 : disposer de données fiables, actuelles et ventilées',
        chiffres: qualite ? [[nf(qualite.part_evenements_officiels_ou_recoupes) + ' %', 'des événements recensés sont officiels ou recoupés'], [nf(qualite.part_indicateurs_verifies) + ' %', 'des indicateurs sont vérifiés']] : [],
        lecture: 'Il n’existe pas de statistique officielle et régulière des départs depuis le Sénégal. Une base ouverte, ventilée par sexe, âge et lieu et mise à jour en continu, contribue à combler ce manque et à suivre l’indicateur 10.7.3.',
        source: 'Contrôle qualité de la base de l’Observatoire' },
    ];
    box.replaceChildren();
    cartes.forEach((c) => {
      const k = el('article', 'odd-carte'); k.style.setProperty('--odd', c.coul);
      const t = el('div', 'odd-tete'); t.appendChild(el('span', 'odd-num', 'ODD ' + c.n)); t.appendChild(el('span', 'odd-titre', c.titre)); k.appendChild(t);
      k.appendChild(el('p', 'odd-cible', c.cible));
      const ch = el('div', 'odd-chiffres');
      c.chiffres.filter(Boolean).forEach(([v, l]) => { const d = el('div', 'odd-chiffre'); d.appendChild(el('span', 'odd-val', v)); d.appendChild(el('span', 'odd-lab', l)); ch.appendChild(d); });
      if (ch.children.length) k.appendChild(ch);
      k.appendChild(el('p', 'odd-lecture', c.lecture));
      k.appendChild(el('p', 'odd-source', 'Source : ' + c.source));
      box.appendChild(k);
    });
  });
})();
