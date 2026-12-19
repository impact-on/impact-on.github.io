# -*- coding: utf-8 -*-
"""Version anglaise de la note « Le coût économique du risque narratif au Sénégal »."""

U_FR = 'https%3A%2F%2Fimpact-on.github.io%2Fcout-risque-narratif%2F'
U_EN = 'https%3A%2F%2Fimpact-on.github.io%2Fen%2Fcout-risque-narratif%2F'
T_FR = 'Le%20co%C3%BBt%20%C3%A9conomique%20du%20risque%20narratif%20au%20S%C3%A9n%C3%A9gal'
T_EN = 'The%20economic%20cost%20of%20narrative%20risk%20in%20Senegal'

PAIRS = [
    ('<html lang="fr">', '<html lang="en">'),
    ('<title>Le coût économique du risque narratif au Sénégal | Impact ON</title>', '<title>The economic cost of narrative risk in Senegal | Impact ON</title>'),
    ("content=\"Combien coûte au Sénégal le récit de risque ? Environ 0,2 % du PIB en 2026 selon le scénario central. Note d'analyse sur la dette, la notation souveraine et le récit.\"",
     'content="How much does the risk narrative cost Senegal? About 0.2% of GDP in 2026 in the central scenario. An analysis note on debt, sovereign ratings and narrative."'),
    ('<meta property="og:title" content="Le coût économique du risque narratif au Sénégal">', '<meta property="og:title" content="The economic cost of narrative risk in Senegal">'),
    ("content=\"Note d'analyse : dette, notation souveraine et récit de risque. Coût central estimé à 0,2 % du PIB en 2026.\"", 'content="Analysis note: debt, sovereign ratings and the risk narrative. Central cost estimated at 0.2% of GDP in 2026."'),
    ('<meta property="og:url" content="https://impact-on.github.io/cout-risque-narratif/">', '<meta property="og:url" content="https://impact-on.github.io/en/cout-risque-narratif/">'),
    ('<meta property="og:locale" content="fr_FR">', '<meta property="og:locale" content="en_GB">'),
    ('content="Le coût économique du risque narratif au Sénégal : 0,2 % du PIB en 2026, scénario central"', 'content="The economic cost of narrative risk in Senegal: 0.2% of GDP in 2026, central scenario"'),
    ('<link rel="canonical" href="https://impact-on.github.io/cout-risque-narratif/">', '<link rel="canonical" href="https://impact-on.github.io/en/cout-risque-narratif/">'),
    ('<a href="../#economie">Toutes les notes</a> <a href="../en/cout-risque-narratif/" hreflang="en" lang="en">EN</a>', '<a href="../#economie">All notes</a> <a href="https://impact-on.github.io/cout-risque-narratif/" hreflang="fr" lang="fr">FR</a>'),
    ('hidden>Nouveau</span><span>Note d\'analyse</span>', 'hidden>New</span><span>Analysis note</span>'),
    ('<h1>Le coût économique du risque narratif au Sénégal</h1>', '<h1>The economic cost of narrative risk in Senegal</h1>'),
    ('<p>Ousseynou Ndoye, 18 décembre 2026</p>', '<p>Ousseynou Ndoye, 18 December 2026</p>'),
    ('<a class="cta" href="cout-risque-narratif-senegal.pdf">Télécharger la note (PDF, 10 pages)</a>', '<a class="cta" href="https://impact-on.github.io/cout-risque-narratif/cout-risque-narratif-senegal.pdf">Download the note (PDF in French, 10 pages)</a>'),
    ('aria-controls="pan">Partager</button>', 'aria-controls="pan">Share</button>'),
    ('<button type="button" class="copy">Copier le lien</button>', '<button type="button" class="copy">Copy link</button>'),
    ('Bonjour%2C%0A%0AJe%20vous%20recommande%20cette%20note%20%3A%20', 'Hello%2C%0A%0AI%20recommend%20this%20note%3A%20'),
    ('https%3A//impact-on.github.io/cout-risque-narratif/', 'https%3A//impact-on.github.io/en/cout-risque-narratif/'),
    ('<h2 id="sh-t">Partager cette note</h2>', '<h2 id="sh-t">Share this note</h2>'),
    ('<aside><nav aria-label="Sommaire"><b>Sommaire</b><ul><li><a href="#introduction">1. Introduction</a></li><li><a href="#contexte">2. Contexte</a></li><li><a href="#méthodologie">3. Méthodologie</a></li><li><a href="#résultats-et-discussion">4. Résultats et discussion</a></li><li><a href="#conclusion-et-recommandations">5. Conclusion et recommandations</a></li><li><a href="#références">Références</a></li></ul></nav></aside>',
     '<aside><nav aria-label="Contents"><b>Contents</b><ul><li><a href="#introduction">1. Introduction</a></li><li><a href="#context">2. Context</a></li><li><a href="#methodology">3. Methodology</a></li><li><a href="#results">4. Results and discussion</a></li><li><a href="#conclusion">5. Conclusion and recommendations</a></li><li><a href="#references">References</a></li></ul></nav></aside>'),
    ("<p>Voir aussi : <a href=\"../risque-narratif/\">Baromètre du risque narratif, Sénégal</a></p><p>Contact : <a href=\"mailto:ndoye20d@gmail.com\">ndoye20d@gmail.com</a>. Les opinions exprimées n'engagent que leur auteur.</p>",
     '<p>See also: <a href="../risque-narratif/">Narrative Risk Barometer, Senegal</a></p><p>Contact: <a href="mailto:ndoye20d@gmail.com">ndoye20d@gmail.com</a>. The views expressed are those of the author alone.</p>'),
    ("{const U='https://impact-on.github.io/cout-risque-narratif/',T='Le coût économique du risque narratif au Sénégal'", "{const U='https://impact-on.github.io/en/cout-risque-narratif/',T='The economic cost of narrative risk in Senegal'"),
    ("o.textContent='Lien copié.'}catch(e){o.textContent='Copiez ce lien : '+U}", "o.textContent='Link copied.'}catch(e){o.textContent='Copy this link: '+U}"),
]

FIGNOTE = '<p class="fn" style="font-size:13px;color:#5b6660">Chart labels are in French.</p>'

MAIN = '''<main class="art"><div class="res"><p><strong>Summary.</strong> The risk narrative is estimated to cost Senegal about CFAF 18 billion a year in extra interest on its 2026 regional bond issues alone. It would also reduce activity by about CFAF 30 billion through lower foreign investment. Depending on the assumptions, the total ranges from 0.1% to 0.4% of GDP.</p>
<p>This cost is real, but small next to the cost of the debt itself. The narrative amplifies a shock that stems from undisclosed liabilities; it did not create it. The response therefore starts with reliable accounts, followed by financial communication that makes them known.</p>
</div>
<h2 id="introduction">1. Introduction</h2>
<p>Since late 2024, Senegal has been borrowing at higher cost, attracting less capital and seeing its sovereign rating fall. These three trends have a known root cause: the discovery of public debt far above the official figures. They have also come with a change of narrative. In the international financial press, a country once presented as stable and soon to produce gas has become a case of "hidden debt" and restructuring.</p>
<p>Does this narrative have a cost of its own? The question matters for policy. If the loss of confidence only reflects the accounts, only correcting them can reduce it. If part of it comes from the way risk is told, interpreted and repeated, other levers exist: transparency, consistent messaging and dialogue with the rating agencies.</p>
<p><strong>Narrative risk</strong> here means the likelihood that the dominant narrative about a country worsens its financing and investment conditions beyond what its fundamentals justify. This is neither a denial of the facts nor an accusation against the press. A narrative can be accurate and still cost more than the facts it reports, because it simplifies, lasts and spreads.</p>
<p>This note has three aims:</p>
<ol type="1">
<li><p>to describe the relationship between debt, narrative and the sovereign rating;</p></li>
<li><p>to give an order of magnitude for the economic cost of the narrative, channel by channel;</p></li>
<li><p>to draw recommendations for the State, its partners and businesses.</p></li>
</ol>
<p>The argument is one of <strong>amplification</strong>. Facts trigger the crisis; the narrative widens its reach and prolongs it. The estimates rely on published data and explicit assumptions that readers can change. They are not based on an econometric estimate.</p>
<h2 id="context">2. Context</h2>
<h3>2.1 Debt revised up by 25 points of GDP</h3>
<p>The crisis began with a large statistical correction. In February 2025, the Court of Auditors put central government debt at end-2023 at <a href="https://fr.allafrica.com/stories/202512310269.html">99.7% of GDP, against 74.4% reported</a>. The 2023 deficit was revised at the same time from 4.9% to 12.3% of GDP.</p>
<p>Debt kept rising. Including the parastatal sector, it reached <a href="https://fr.allafrica.com/stories/202512310269.html">132% of GDP at end-2024</a>. The IMF suspended its USD 1.8 billion programme. A staff-level agreement on a new USD 2.2 billion programme was reached on <a href="https://imf-fmi.africa-newsroom.com/press/international-monetary-fund-imf-reaches-stafflevel-agreement-on-an-extended-credit-facility-arrangement-with-senegal?lang=en">1 September 2026</a>, together with a treatment of foreign-currency debt under the G20 Common Framework. The IMF Executive Board is due to consider it on <a href="https://www.seneplus.com/article/le-verdict-du-fmi-se-precise">21 or 22 December</a>.</p>
<p>The weight of this debt shows in the budget. Interest absorbs <a href="https://www.riotimesonline.com/senegal-credit-rating-caa2-moodys-2026/">23.7% of government revenue in 2026, against 16.1% in 2023</a>. The draft 2027 budget law provides for <a href="https://www.seneweb.com/fr/news/Economie/depenses-recettes-dette-enjeux-decouvrez-en-exclusivite-les-chiffres-cles-du-budget-2027-du-senegal_n_999000682.html">CFAF 1,303.9 billion in interest</a>, more than domestically financed investment (CFAF 956.8 billion).</p>
<h3>2.2 A rating on the brink of default</h3>
<p>The agencies reacted quickly. In two years, the foreign-currency rating lost seven notches at Moody's, from Ba3 to Ca, and six at S&amp;P, from B+ to CC. Moody's now expects <a href="https://www.lejecos.com/DETTE-DU-SENEGAL-Le-terrain-ideal-des-vautours_a31934.html">losses of 35% to 65%</a> for private external creditors.</p>
<p>Two caveats apply. CFA franc debt, which is rated higher, is excluded from the announced scope. And Senegal <a href="https://afreeque.com/fr/news/suivi/dette-souveraine-du-senegal">was still meeting its obligations</a> in November 2026.</p>
<h3>2.3 A resilient but two-speed economy</h3>
<p>The crisis narrative hides a more mixed reality. GDP grew by <a href="https://imf-fmi.africa-newsroom.com/press/international-monetary-fund-imf-reaches-stafflevel-agreement-on-an-extended-credit-facility-arrangement-with-senegal?lang=en">6.7% in 2025</a>, thanks to the first full year of oil production. Excluding hydrocarbons, growth was only 2.2%, before rebounding to 4.7% year on year in the first quarter of 2026. This non-hydrocarbon economy, which provides most jobs, is also the most exposed to the cost of credit and to government payment delays.</p>
<h3>2.4 A narrative that has turned critical</h3>
<figure><img src="https://impact-on.github.io/cout-risque-narratif/notation-recit.png" width="1344" height="862" alt="Figure 1. Ratings and narrative risk index" loading="lazy"><figcaption>Figure 1. Ratings: S&amp;P, Trading Economics, APRM, Reuters. CNRI: Cabinet GAC prototype up to 2026Q2; 2026Q3 estimated and 2026Q4 provisional (O. Ndoye).</figcaption></figure>
''' + FIGNOTE + '''
<p>The Country Narrative Risk Index (CNRI) sums up the pressure of international media coverage on the country's financial credibility. It rose from 21 out of 100 in early 2022 to 91 at end-2026, above the critical threshold of 80 for a year.</p>
<p>Its path has three phases. From 2022 to mid-2024, it rose in fits and starts, in step with the political tensions of 2023 and the postponement of the presidential election. In the fourth quarter of 2024, it jumped 19 points when the debt was revealed. It then rose almost without pause, driven by the suspension of the IMF programme, rating downgrades, the restructuring announcement and the conflict between institutions.</p>
<h2 id="methodology">3. Methodology</h2>
<h3>3.1 Analytical framework</h3>
<p>The narrative works in a loop. Debt feeds both the rating and the narrative. Narrative and rating then reinforce each other, and their combined effect raises the cost of financing, which adds to the debt. The direct link between debt and rating remains the strongest: it is the one to address first.</p>
<figure><img src="https://impact-on.github.io/cout-risque-narratif/boucle-dette-recit.png" width="1344" height="714" alt="Figure 2. Relationship between debt, narrative, rating and financing" loading="lazy"><figcaption>Figure 2. Relationship between debt, narrative, rating and financing. Author's diagram.</figcaption></figure>
<h3>3.2 Measuring the narrative</h3>
<p>The CNRI combines five components scored from 0 to 100: media tone (30%), concentration on risk (25%), institutional credibility (20%), exposure in the media followed by investors (15%) and market reaction (10%). In this note, it is used to describe how the narrative has changed. It is not used to compute the costs.</p>
<h3>3.3 Costing in three steps</h3>
<p><strong>Step 1: measure the observed gap.</strong> For each channel, Senegal's situation is compared with a benchmark. For interest rates, the benchmark is Côte d'Ivoire, which borrows in the same currency, on the same market and from the same banks. For foreign investment, it is the 2019 level, before the peak of the oil and gas projects.</p>
<p><strong>Step 2: isolate the narrative's share.</strong> The observed gap mainly reflects the fiscal situation. Only a fraction is attributed to the narrative, based on the literature or, failing that, on an assumption.</p>
<p><strong>Step 3: compute three scenarios.</strong> The low scenario uses the most cautious assumptions, the high scenario the strongest.</p>
<div class="tw"><table>
<thead><tr class="header"><th>Parameter</th><th>Low</th><th>Central</th><th>High</th><th>Rationale</th></tr></thead>
<tbody>
<tr class="odd"><td>Interest premium due to the narrative (points)</td><td>0.29</td><td>0.66</td><td>0.91</td><td>Low: Nigeria; high: Egypt; South Africa (0.05), which is rated higher, is excluded (<a href="https://wathi.org/wp-content/uploads/2024/11/Cost-of-Media-Stereotypes-Full-Report-Oct24.pdf">Africa No Filter</a>). Central: Senegal (<a href="https://global-prod.acquia.undp.org/sites/g/files/zskgke326/files/2023-04/Policy%20Brief%20-%20Lowering%20the%20Costs%20of%20Development%20Finance%20in%20Africa%20-%20UNDP%20April%202023.pdf">UNDP, 2023</a>)</td></tr>
<tr class="even"><td>Share of the FDI decline due to the narrative</td><td>5%</td><td>10%</td><td>20%</td><td>Author's assumption, no direct source</td></tr>
<tr class="odd"><td>Local value added per franc invested</td><td>0.5</td><td>0.5</td><td>0.5</td><td>Assumption; the rest is imported</td></tr>
</tbody></table></div>
<p>UNDP compared agency ratings with those of a model based mainly on fundamentals. For Senegal's Eurobonds, the gap meant a yield of 8.70% instead of 8.04%. This figure measures the subjectivity of ratings, not the media narrative in the strict sense. It is, however, the closest estimate available for Senegal.</p>
<h3>3.4 Data and conversions</h3>
<p>The amounts come from budget documents, auction results on the WAEMU market and UNCTAD. 2026 GDP is estimated at about CFAF 22,800 billion, derived from the projected deficit (CFAF 1,735.2 billion, or 7.6% of GDP). The exchange rate used is CFAF 588 per dollar.</p>
<h2 id="results">4. Results and discussion</h2>
<h3>4.1 Debt, narrative and rating: three curves, one shock</h3>
<p>The rating and the narrative deteriorate together because they react to the same event. Before October 2024, the agencies were rating the country on inaccurate accounts. The rating was then probably too favourable, while the narrative was already tightening for political reasons. The revelation of the debt brought the two into line.</p>
<p>The narrative then weighed on the relationship in three ways.</p>
<ul>
<li><p><strong>It blurs the figures.</strong> Several debt ratios circulate at the same time: <a href="https://www.cnbcafrica.com/2026/moodys-pushes-senegals-foreign-currency-rating-deeper-into-junk">97%</a>, <a href="https://www.riotimesonline.com/senegal-credit-rating-caa2-moodys-2026/">108%</a>, <a href="https://www.financialafrik.com/2026/11/11/senegal-2027-un-budget-de-verite-premier-pas-vers-la-stabilite/">124%</a> or <a href="https://fr.allafrica.com/stories/202512310269.html">132% of GDP</a>. Dates and scopes differ, but few articles say so. For an investor, this dispersion is itself a risk signal.</p></li>
<li><p><strong>It makes the same news count twice.</strong> In October 2025, the <a href="https://aprm.au.int/index.php/en/news/press-releases/2025-10-17/aprm-raises-concerns-over-moodys-recent-downgrade-senegal">African Peer Review Mechanism</a> challenged Moody's decision: the audit findings cited were already public and already reflected in earlier ratings.</p></li>
<li><p><strong>It sets the meaning of announcements.</strong> In September 2026, the government presented its plan as distinct from a conventional restructuring. <a href="https://www.ndarinfo.com/Dette-S-P-degrade-la-note-du-Senegal-juste-apres-l-accord-avec-le-FMI_a46516.html">S&amp;P treated it as a restructuring</a> and cut three notches. The gap between the word used and the markets' reading fuelled distrust.</p></li>
</ul>
<p>Conversely, each downgrade produces a wave of articles and worsens the narrative. The relationship is therefore circular, and it would be misleading to present the narrative as the cause of the downgrades.</p>
<h3>4.2 First channel: the cost of borrowing</h3>
<p>Shut out of the Eurobond market, where its bonds trade at around <a href="https://fr.allafrica.com/stories/202612010449.html">50% of face value</a>, the State borrows mainly on the regional market. There, it pays far more than Côte d'Ivoire. In early December 2026, the gap was 3.96 points at one year, 1.96 points at three years and 1.29 points at five years. Weighted by the amounts raised by Senegal, it reaches 2.65 points.</p>
<p>The gap is widest at short maturities, reflecting concern about immediate liquidity. That is also where the State borrows most: one-year bills accounted for 47% of the <a href="https://beninwebtv.bj/senegal-tresor-emission-rachat-titres-decembre-2026/">4 December auction</a>.</p>
<figure><img src="https://impact-on.github.io/cout-risque-narratif/taux-senegal-cote-ivoire.png" width="1344" height="622" alt="Figure 3. Weighted average auction yields, Senegal and Côte d'Ivoire" loading="lazy"><figcaption>Figure 3. Weighted average yields at auctions. Sources: Bénin Web TV and Lejecos, based on UMOA-Titres.</figcaption></figure>
<p>Applied to the <a href="https://notreafrik.com/dette-senegal-marche-regional-taux/">CFAF 2,800 billion</a> issued since January, a gap of this size would mean about CFAF 74 billion in interest a year. Most of it reflects fundamentals, since Côte d'Ivoire is far less indebted. The share attributed to the narrative ranges from <strong>CFAF 8 to 25 billion, with a central value of 18 billion</strong>, or a quarter of the observed gap.</p>
<h3>4.3 Second channel: foreign investment</h3>
<p>Foreign direct investment (FDI) inflows fell from USD 3.3 billion in 2024 to <a href="https://unctad.org/system/files/official-document/wir2026_annex-tables_en.pdf">USD 37 million in 2025</a>. Attributing this fall to the narrative would be a mistake. It stems first from the <a href="https://www.financialafrik.com/2026/07/29/senegal-leffondrement-des-investissements-directs-etrangers-interpelle/">end of the major projects</a> at Sangomar and Grand Tortue Ahmeyim.</p>
<p>To remove this effect, the benchmark used is 2019, before the peak of these projects (<a href="https://unctad.org/system/files/official-document/wir2025_annex-tables_en.pdf">USD 1.07 billion</a>). The shortfall is then about USD 1 billion, or CFAF 605 billion and 2.6% of GDP. If 10% of this shortfall is due to the narrative, CFAF 60 billion of investment did not happen. <strong>Lost activity would be CFAF 30 billion, within a range of 15 to 60 billion.</strong></p>
<figure><img src="https://impact-on.github.io/cout-risque-narratif/ide-senegal.png" width="1344" height="628" alt="Figure 4. FDI inflows to Senegal" loading="lazy"><figcaption>Figure 4. Source: UNCTAD, World Investment Report 2025 (2019) and 2026 (2020–2025).</figcaption></figure>
<p>This is the most fragile result in the note. The 10% share is an assumption. The 2025 figure may be revised, as the 2024 figure was (from 2.0 to 3.3 billion).</p>
<h3>4.4 The overall cost</h3>
<p>For 2026, the central cost combines CFAF 18 billion in interest, which weighs on the budget, and CFAF 30 billion in lost activity, which weighs on output.</p>
<div class="tw"><table>
<thead><tr class="header"><th>CFAF billion, 2026</th><th>Low</th><th>Central</th><th>High</th></tr></thead>
<tbody>
<tr class="odd"><td>Interest on regional issues</td><td>8</td><td>18</td><td>25</td></tr>
<tr class="even"><td>Activity lost through lower FDI</td><td>15</td><td>30</td><td>60</td></tr>
<tr class="odd"><td>Total, for reference</td><td>23</td><td>49</td><td>86</td></tr>
<tr class="even"><td>As % of GDP</td><td>0.1</td><td>0.2</td><td>0.4</td></tr>
</tbody></table></div>
<p>Totals are computed before rounding. Three comparisons help put these amounts in perspective.</p>
<ul>
<li><p><strong>Compared with the debt, the cost is modest.</strong> The rise in the interest burden since 2023 amounts to about CFAF 445 billion a year. The narrative's central share is only 4% of that.</p></li>
<li><p><strong>Compared with fiscal space, it matters.</strong> CFAF 18 billion is a tenth of the <a href="https://senego.com/projet-de-budget-2027-deficit-prevu-a-47-contre-76-en-2026_2020916.html">CFAF 176 billion cut</a> planned in 2027 to State-financed investment.</p></li>
<li><p><strong>Over time, it adds up.</strong> If the premium spread to the <a href="https://fr.allafrica.com/stories/202612110399.html">CFAF 8,682 billion</a> of domestic debt as it is rolled over, the central cost would reach CFAF 57 billion a year.</p></li>
</ul>
<h3>4.5 The most exposed sectors</h3>
<p>Not all sectors are affected by the narrative in the same way. The narrative risk barometer scores their vulnerability from 0 to 100 across six channels, including external financing, public procurement and exposure to sovereign risk. Scores are set by expert judgement.</p>
<div class="tw"><table>
<thead><tr class="header"><th>Sector</th><th>Vulnerability</th><th>Main channel</th></tr></thead>
<tbody>
<tr class="odd"><td>Energy and electricity</td><td>67</td><td>External financing, public procurement</td></tr>
<tr class="even"><td>Construction and infrastructure</td><td>62</td><td>Public procurement and arrears</td></tr>
<tr class="odd"><td>Banking and insurance</td><td>61</td><td>Government securities on the balance sheet</td></tr>
<tr class="even"><td>Transport and port</td><td>57</td><td>External financing</td></tr>
<tr class="odd"><td>Hydrocarbons</td><td>56</td><td>External financing</td></tr>
<tr class="even"><td>Tourism and hotels</td><td>52</td><td>Country image</td></tr>
</tbody></table></div>
<p>Banks deserve particular attention. S&amp;P considers the exposure of the banks it rates to be <a href="https://tb.africa/african-banks-avoid-losses-in-senegals-debt-shake-up/">limited</a>, because their Senegalese securities are in CFA francs. A narrative suggesting that the debt treatment might be extended to this debt would therefore hit the core of the financial system, even without any official decision.</p>
<h3>4.6 What 2027 could change</h3>
<p>The 2027 cost will depend mainly on three events: the IMF decision, the payment of about EUR 365 million due in March, and the agreement with creditors. The amounts below apply the three premiums to the <a href="https://www.seneweb.com/fr/news/Economie/depenses-recettes-dette-enjeux-decouvrez-en-exclusivite-les-chiffres-cles-du-budget-2027-du-senegal_n_999000682.html">CFAF 4,734 billion</a> of planned market and programme borrowing.</p>
<div class="tw"><table>
<thead><tr class="header"><th>2027 scenario</th><th>Course of events</th><th>CNRI end-2027</th><th>Interest due to the narrative (CFAF billion)</th></tr></thead>
<tbody>
<tr class="odd"><td>Favourable</td><td>Programme approved, agreement with creditors in the first half, political calm</td><td>62</td><td>14</td></tr>
<tr class="even"><td>Central</td><td>Programme approved, prolonged negotiations</td><td>74</td><td>31</td></tr>
<tr class="odd"><td>Adverse</td><td>Programme postponed, payment incident, political tension</td><td>92</td><td>43</td></tr>
</tbody></table></div>
<p>Moving from the adverse to the favourable scenario would save nearly CFAF 30 billion a year.</p>
<h3>4.7 Limitations</h3>
<ul>
<li><p><strong>The narrative's share is not observed.</strong> It is borrowed from studies of other countries or of the subjectivity of ratings.</p></li>
<li><p><strong>Côte d'Ivoire is an imperfect benchmark.</strong> It shares Senegal's currency and market, but not its fiscal situation.</p></li>
<li><p><strong>The total is partial.</strong> Tourism, credit to businesses and projects postponed by local firms are not costed, for lack of data.</p></li>
<li><p><strong>The 2027 base is broad.</strong> It includes programme loans, whose rates depend little on the market.</p></li>
<li><p><strong>The CNRI used here relies on expert judgement</strong>, not on an article count. Statistical tests over 20 quarters did not establish an effect of the narrative on the rating.</p></li>
</ul>
<h2 id="conclusion">5. Conclusion and recommendations</h2>
<h3>5.1 Conclusion</h3>
<p>Narrative risk has a cost, of the order of 0.2% of GDP in 2026 in the central scenario. It comes on top of a much heavier debt crisis.</p>
<p>Debt, narrative and rating form a loop. Breaking out of it requires acting on the reliability of the accounts and on the way they are explained.</p>
<h3>5.2 Recommendations</h3>
<p><strong>For the State</strong></p>
<ol type="1">
<li><p><strong>Publish a single, reconciled debt ratio every quarter.</strong> The <a href="https://fr.allafrica.com/stories/202612110399.html">December 2026 bulletin</a> gives no debt-to-GDP ratio, interest bill or arrears. A bridge table between scopes would end the dispersion of figures.</p></li>
<li><p><strong>Adopt a common vocabulary on restructuring.</strong> All authorities should use the same terms as the IMF and creditors.</p></li>
<li><p><strong>Protect the regional market.</strong> Confirm in writing the exclusion of CFA franc debt, if it is maintained, and publish an issuance calendar. Reduce the share of one-year bills, where the premium is highest.</p></li>
<li><p><strong>Set up an investor and rating agency relations unit.</strong> Send data before each rating committee and correct errors.</p></li>
</ol>
<p><strong>For technical and financial partners</strong></p>
<ol start="5" type="1">
<li><p><strong>Support data production.</strong> Funding updates to debt statistics, including parastatal debt, does more for credibility than an image campaign.</p></li>
<li><p><strong>Support the African initiative on credit ratings.</strong> Since 2023, UNDP has recommended greater transparency in agency methods and a pan-African rating agency.</p></li>
</ol>
<p><strong>For businesses and the media</strong></p>
<ol start="7" type="1">
<li><p><strong>Plan around sensitive dates.</strong> Align cash management with IMF decisions and payment dates.</p></li>
<li><p><strong>Specify the figures quoted.</strong> Stating the date and scope of each debt ratio would remove part of the confusion.</p></li>
</ol>
<p><strong>One indicator to watch.</strong> The one-year yield gap with Côte d'Ivoire (3.96 points) is public and frequent. Bringing it below 2 points would signal the start of a return of confidence.</p>
<h2 id="references">References</h2>
<p><strong>Institutions.</strong> UNCTAD, World Investment Report, annex tables <a href="https://unctad.org/system/files/official-document/wir2025_annex-tables_en.pdf">2025</a> and <a href="https://unctad.org/system/files/official-document/wir2026_annex-tables_en.pdf">2026</a>; IMF, <a href="https://imf-fmi.africa-newsroom.com/press/international-monetary-fund-imf-reaches-stafflevel-agreement-on-an-extended-credit-facility-arrangement-with-senegal?lang=en">press release of 1 September 2026</a>; APRM, <a href="https://aprm.au.int/index.php/en/news/press-releases/2025-10-17/aprm-raises-concerns-over-moodys-recent-downgrade-senegal">press release of 17 October 2025</a>; UNDP (2023), <a href="https://global-prod.acquia.undp.org/sites/g/files/zskgke326/files/2023-04/Policy%20Brief%20-%20Lowering%20the%20Costs%20of%20Development%20Finance%20in%20Africa%20-%20UNDP%20April%202023.pdf">Lowering the Cost of Borrowing in Africa</a>.</p>
<p><strong>Studies and indices.</strong> Africa No Filter (2024), <a href="https://wathi.org/wp-content/uploads/2024/11/Cost-of-Media-Stereotypes-Full-Report-Oct24.pdf">The Cost of Media Stereotypes to Africa</a>; Cabinet GAC and Impact ON (2026), Narrative risk index and barometer, Senegal.</p>
<p><strong>Ratings, auctions and press.</strong> <a href="https://tradingeconomics.com/senegal/rating">Trading Economics</a>; <a href="https://www.lejecos.com/La-Cote-d-Ivoire-encaisse-96389-milliards-de-FCFA-au-niveau-du-marche-financier-de-l-UEMOA_a31945.html">Lejecos, Côte d'Ivoire auction</a>; other sources are linked in the text.</p>
'''
