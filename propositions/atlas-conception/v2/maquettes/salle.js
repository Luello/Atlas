// Salle d'Atlas, maquette v2 (livrable L3). Données réelles publiées par le prototype (donnees.js), rendu MapLibre.
// Un seul état de contexte ; les vues émettent des intentions (`agir`), l'état les applique, puis tout se redessine
// (règles 1 à 3 du moteur de contexte, dossier 4.6). Le survol reste hors de l'état partagé.
'use strict';
const A = window.ATLAS;
const ARCHI = window.ARCHI;
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const jeton = (v) => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const nombre = new Intl.NumberFormat('fr-FR');
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const teinte = (t) => (t || '').split(',').pop().trim() || jeton('--donnees-sans');
const telephone = () => matchMedia('(max-width: 767px)').matches;
const sansMouvement = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

// Libellés des thèmes : proposés par la maquette (le registre n'en publie pas), à valider par T.
const THEMES = { population: 'Population', cohesion: 'Cohésion sociale', economie: 'Économie et emploi', logement: 'Logement',
  services: 'Services', environnement: 'Environnement', institutions: 'Institutions' };
const DISPOSITIONS = { explorer: 'Explorer', diagnostiquer: 'Diagnostiquer et comparer', acteurs: 'Acteurs', preparer: 'Préparer' };
// Familles de lieux : onze familles pour cinq teintes catégorielles ; deux familles de même teinte se distinguent par leur pictogramme ; employeurs en encre neutre (à valider par T).
const COULEUR_FAMILLE = { collectivite: '--donnees-cat-1', etat: '--donnees-cat-4', social: '--donnees-cat-3', emploi: '--donnees-cat-2',
  justice: '--donnees-cat-5', securite: '--donnees-cat-5', professions: '--donnees-cat-2', transport: '--donnees-reference' };
const CERTITUDE = { registre: ['●', 'inscrite dans un registre public'], droit: ['§', 'prévue par la loi'], declare: ['◐', 'déclarée'],
  deduit: ['≈', 'déduite'], incertain: ['?', 'incertaine'] };

// ------------------------------------------------------------------ index des données
const COMMUNES = new Map(A.communes.features.map((f) => [f.properties.code, f.properties]));
const EPCI = A.epci;
const QUESTIONS = Object.entries(A.themes).flatMap(([t, qs]) => qs.map((q) => ({ ...q, theme: t })));
const COMP = A.competences;
const INDEX_COMP = new Map(COMP.communes.map((c, i) => [c, i]));
const TYPES_LIEUX = A.lieux.types;
const LIEUX = A.lieux.lieux.map(([id, n, k, lon, lat, c, r]) => ({ id, n, k, lon, lat, c, r, famille: TYPES_LIEUX[k]?.famille }));
const ACT = A.acteurs_epci;
const membres = (epci) => [...COMMUNES.values()].filter((c) => c.epci === epci).map((c) => c.code);
const nomDe = (code) => COMMUNES.get(code)?.nom ?? EPCI[code]?.nom ?? code;
const question = () => QUESTIONS.find((q) => q.theme === etat.t && q.id === etat.q) ?? QUESTIONS[0];
const couche = () => A.couches[etat.c];

// ------------------------------------------------------------------ état de contexte
const etat = { d: 'explorer', t: 'population', q: 'ages', c: 'indice-de-vieillissement', s: '21425', l: 'd:21', pol: 'mobilite',
  cmp: [], classe: null, lieu: null, archi: false, an: null, compare: 'semblables', feuille: 'moyenne' };

function lireAdresse() {
  const p = new URLSearchParams(location.search);
  for (const k of ['d', 't', 'q', 'c', 's', 'l', 'pol']) if (p.get(k)) etat[k] = p.get(k);
  if (p.get('cmp')) etat.cmp = p.get('cmp').split(',').filter((c) => COMMUNES.has(c));
  etat.archi = p.get('archi') === '1';
  if (!A.themes[etat.t]) etat.t = 'population';
  if (!question().couches.includes(etat.c)) etat.c = question().couches.find((c) => A.couches[c]) ?? etat.c;
}
function ecrireAdresse(ajouter) {
  const p = new URLSearchParams({ d: etat.d, t: etat.t, q: etat.q, c: etat.c, l: etat.l });
  if (etat.s) p.set('s', etat.s);
  if (etat.d === 'acteurs') p.set('pol', etat.pol);
  if (etat.cmp.length) p.set('cmp', etat.cmp.join(','));
  if (etat.archi) p.set('archi', '1');
  history[ajouter ? 'pushState' : 'replaceState'](null, '', `?${p}`);
}

// Les vues n'écrivent jamais l'état : elles demandent. `ajouter` : l'intention entre dans l'historique (retour arrière).
function agir(intention, v) {
  let ajouter = false;
  switch (intention) {
    case 'disposition': etat.d = v; break;
    case 'theme': etat.t = v; etat.q = A.themes[v][0].id; etat.c = A.themes[v][0].couches.find((c) => A.couches[c]); etat.classe = null; break;
    case 'question': [etat.t, etat.q] = v; etat.c = question().couches.find((c) => A.couches[c]); etat.classe = null; break;
    case 'couche': etat.c = v; etat.classe = null; break;
    case 'selection': etat.s = v; etat.lieu = null; break;
    case 'entrer': etat.l = v; ajouter = true; cadrer(v); break;
    case 'lieu': etat.l = v; ajouter = true; cadrer(v); break;
    case 'classe': etat.classe = etat.classe === v ? null : v; break;
    case 'comparer': etat.cmp = etat.cmp.includes(v) ? etat.cmp.filter((c) => c !== v) : [...etat.cmp, v].slice(-8); break;
    case 'politique': etat.pol = v; break;
    case 'lieu-ouvert': etat.lieu = v; break;
    case 'archi': etat.archi = !etat.archi; break;
    case 'compare': etat.compare = v; break;
    case 'periode': etat.an = v; break;
    case 'effacer': if (etat.lieu) etat.lieu = null; else if (etat.classe != null) etat.classe = null; else etat.s = null; break;
  }
  ecrireAdresse(ajouter);
  rendre();
}
addEventListener('popstate', () => { lireAdresse(); cadrer(etat.l, true); rendre(); });

// ------------------------------------------------------------------ valeurs et phrases (modèles de phrases, jamais de texte libre)
function valeurDe(code) {
  const c = couche();
  if (!c) return null;
  if (EPCI[code]) return c.epci?.[code] ?? null;
  if (code === '21') return c.departement ?? null;
  return c.valeurs?.[code] ?? null;
}
const texteValeur = (v) => (v == null ? 'Pas encore disponible' : v.m ? v.m : v.t);
// Une phrase par état, reprise de la chaîne (proto/regles.py, PHRASES_ETAT) ; le mot du producteur est gardé tel quel.
const PHRASES_ETAT = {
  'Secret statistique': 'le producteur ne diffuse pas cette valeur (secret statistique)',
  'Non diffusé': 'trop peu de cas pour publier une valeur sûre à cette échelle (« non diffusé »)',
  'Moins de 20 cas': 'trop peu de cas pour publier une valeur sûre à cette échelle (« moins de 20 cas »)',
  'Moins de 20 salariés': 'trop peu de cas pour publier une valeur sûre à cette échelle (« moins de 20 salariés »)',
  'Hors du champ': 'cette source ne couvre pas ce territoire',
  'Pas encore disponible': "la valeur n'est pas encore disponible",
  'Sans objet': 'sans objet pour ce territoire',
  'Aucune exploitation': 'aucune exploitation agricole recensée'
};
const phraseEtat = (m) => PHRASES_ETAT[m] ?? `valeur non publiée (« ${m} »)`;
const unite = () => couche()?.unite ?? '';
function phraseSynthese(code) {
  const c = couche(), v = valeurDe(code), nom = nomDe(code);
  if (!c) return 'Cette couche n\'est pas publiée.';
  if (!v) return `${nom} : la valeur n'est pas publiée pour ce territoire.`;
  if (v.m) return `${nom}, ${c.titre.toLowerCase()} (${c.periode}) : ${phraseEtat(v.m)}. La carte hachure cette commune.`;
  const lecture = A.lectures[c.id];
  const base = `${c.titre} à ${nom} : ${v.t} ${c.unite} (${c.periode}).`;
  // Comme le site (server/territoire.js) : au-dessus, au-dessous, rien à l'égalité ni du côté sans modèle.
  const lu = lecture && typeof v.v === 'number' ? (v.v > lecture.seuil ? lecture.dessus : v.v < lecture.seuil ? lecture.dessous : null) : null;
  if (lu) return `${base} ${lu.replaceAll('{nom}', nom)}`;
  // Les classes publiées sont numérotées à partir de 0 (proto/cartographie.py, classer).
  const k = 'k' in v ? c.classes?.[v.k] : null;
  return k && c.mode !== 'categories' ? `${base} Classe « ${k.libelle} » sur ${c.classes.length}, parmi les ${nombre.format(COMMUNES.size)} communes de la Côte-d'Or.` : base;
}

// ------------------------------------------------------------------ carte
const tous = A.communes.features;
const emprise = (codes) => {
  const b = [180, 90, -180, -90];
  for (const f of tous) if (!codes || codes.includes(f.properties.code)) {
    const polys = f.geometry.type === 'Polygon' ? [f.geometry.coordinates] : f.geometry.coordinates;
    for (const p of polys) for (const [x, y] of p[0]) { b[0] = Math.min(b[0], x); b[1] = Math.min(b[1], y); b[2] = Math.max(b[2], x); b[3] = Math.max(b[3], y); }
  }
  return [[b[0], b[1]], [b[2], b[3]]];
};
const codesDuLieu = (l) => (l.startsWith('c:') ? [l.slice(2)] : l.startsWith('e:') ? membres(l.slice(2)) : null);
const marge = () => (telephone() ? { top: 30, left: 20, right: 20, bottom: Math.round(innerHeight * 0.45) } : 40);
function cadrer(l, net) {
  if (!carte) return;
  carte.fitBounds(emprise(codesDuLieu(l)), { padding: marge(), duration: net || sansMouvement() ? 0 : 600, maxZoom: 12.5 });
}

let carte = null, pret = false, survole = null;
function hachure() {
  const c = document.createElement('canvas'); c.width = c.height = 12;
  const g = c.getContext('2d');
  g.fillStyle = jeton('--surface-sourde'); g.fillRect(0, 0, 12, 12);
  g.strokeStyle = jeton('--filet-fort'); g.lineWidth = 1.4;
  for (const o of [-12, 0, 12]) { g.beginPath(); g.moveTo(o, 12); g.lineTo(o + 12, 0); g.stroke(); }
  return g.getImageData(0, 0, 12, 12);
}
function initCarte() {
  carte = new maplibregl.Map({
    container: 'carte', attributionControl: false, dragRotate: false, pitchWithRotate: false, touchPitch: false,
    preserveDrawingBuffer: true, minZoom: 6, maxZoom: 14, bounds: emprise(), fitBoundsOptions: { padding: marge() },
    style: { version: 8, sources: {}, layers: [{ id: 'fond', type: 'background', paint: { 'background-color': jeton('--carte-fond') } }] }
  });
  carte.keyboard.disable(); // les flèches choisissent une commune voisine (navigation au clavier ci-dessous)
  carte.touchZoomRotate.disableRotation();
  carte.addControl(new maplibregl.NavigationControl({ showCompass: false }), 'top-right');
  carte.addControl(new maplibregl.ScaleControl({ unit: 'metric', maxWidth: 90 }), 'bottom-right');
  carte.on('load', () => {
    carte.addImage('hachure', hachure(), { pixelRatio: 2 });
    carte.addSource('communes', { type: 'geojson', data: A.communes, promoteId: 'code' });
    carte.addSource('epci', { type: 'geojson', data: { type: 'FeatureCollection', features: Object.entries(A.limites_epci).map(([code, segs]) => ({ type: 'Feature', properties: { code }, geometry: { type: 'MultiLineString', coordinates: segs } })) } });
    carte.addSource('dep', { type: 'geojson', data: { type: 'Feature', properties: {}, geometry: { type: 'MultiLineString', coordinates: A.limite_departement } } });
    carte.addSource('lieux', { type: 'geojson', data: { type: 'FeatureCollection', features: LIEUX.map((l) => ({ type: 'Feature', properties: { id: l.id, k: l.k, c: l.c, famille: l.famille ?? 'autre' }, geometry: { type: 'Point', coordinates: [l.lon, l.lat] } })) }, promoteId: 'id' });
    const ligne = (id, source, couleur, largeur, filtre, extra = {}) => carte.addLayer({ id, type: 'line', source, ...(filtre ? { filter: filtre } : {}), paint: { 'line-color': couleur, 'line-width': largeur, ...extra } });
    carte.addLayer({ id: 'aplat', type: 'fill', source: 'communes', paint: { 'fill-color': jeton('--donnees-sans'), 'fill-opacity': ['case', ['boolean', ['feature-state', 'eteint'], false], 0.16, 1] } });
    carte.addLayer({ id: 'secret', type: 'fill', source: 'communes', filter: ['in', ['get', 'code'], ['literal', []]], paint: { 'fill-pattern': 'hachure' } });
    ligne('contours', 'communes', jeton('--filet-fort'), ['interpolate', ['linear'], ['zoom'], 7, 0.25, 11, 0.9], undefined, { 'line-opacity': 0.6 });
    ligne('ressort', 'communes', jeton('--terre'), 2.2, ['in', ['get', 'code'], ['literal', []]]);
    ligne('epci', 'epci', jeton('--encre-2'), ['interpolate', ['linear'], ['zoom'], 7, 1, 11, 2.2]);
    ligne('dep', 'dep', jeton('--encre'), 1.6);
    ligne('principal', 'epci', jeton('--action'), 3.2, ['==', ['get', 'code'], '']);
    ligne('principal-commune', 'communes', jeton('--action'), 3.2, ['==', ['get', 'code'], '']);
    ligne('comparaison', 'communes', jeton('--encre'), 2, ['in', ['get', 'code'], ['literal', []]], { 'line-dasharray': [2, 1.2] });
    ligne('survol', 'communes', jeton('--encre'), 1.4, ['==', ['get', 'code'], '']);
    ligne('selection', 'communes', jeton('--encre'), 3.4, ['==', ['get', 'code'], '']);
    carte.addLayer({ id: 'lieux', type: 'circle', source: 'lieux', filter: ['in', ['get', 'k'], ['literal', []]], paint: {
      'circle-radius': ['interpolate', ['linear'], ['zoom'], 7, 3.5, 12, 7],
      'circle-color': ['match', ['get', 'famille'], ...Object.entries(COULEUR_FAMILLE).flatMap(([f, v]) => [f, jeton(v)]), jeton('--encre-2')],
      'circle-stroke-color': '#fff', 'circle-stroke-width': 1.5 } });
    carte.addLayer({ id: 'lieu-ouvert', type: 'circle', source: 'lieux', filter: ['==', ['get', 'id'], ''], paint: { 'circle-radius': 9, 'circle-color': 'rgba(0,0,0,0)', 'circle-stroke-color': jeton('--encre'), 'circle-stroke-width': 2.5 } });
    pret = true;
    cadrer(etat.l, true);
    rendre();
  });
  carte.on('mousemove', 'aplat', (e) => { const code = e.features[0]?.properties.code; if (code !== survole) { survole = code; rendreSurvol(); } });
  carte.on('mouseleave', 'aplat', () => { survole = null; rendreSurvol(); });
  carte.on('mouseenter', 'lieux', () => { carte.getCanvas().style.cursor = 'pointer'; });
  carte.on('mouseleave', 'lieux', () => { carte.getCanvas().style.cursor = ''; });
  carte.on('click', (e) => {
    const lieu = carte.queryRenderedFeatures(e.point, { layers: ['lieux'] })[0];
    if (lieu) return agir('lieu-ouvert', lieu.properties.id);
    const f = carte.queryRenderedFeatures(e.point, { layers: ['aplat'] })[0];
    if (!f) return;
    const code = f.properties.code;
    if (e.originalEvent.shiftKey) return agir('comparer', code);
    agir('selection', code);
    annoncer(`${nomDe(code)} choisie. ${texteValeur(valeurDe(code))} ${valeurDe(code)?.m ? '' : unite()}. Entrée pour y entrer.`);
  });
  carte.on('dblclick', (e) => e.preventDefault()); // pas de double-clic caché (C4) : on entre par « Entrer »
  carte.doubleClickZoom.disable();
  carte.on('moveend', () => rendreEchelle());
}

// Appliquer l'état à la carte : valeurs (feature-state), calques, sélection, lieux.
function rendreCarte() {
  if (!pret) return;
  const c = couche(), acteurs = etat.d === 'acteurs';
  if (acteurs) {
    const pol = COMP.politiques.find((p) => p.id === etat.pol);
    const loi = new Set(pol.loi ?? []);
    carte.setPaintProperty('aplat', 'fill-color', ['match', ['feature-state', 'p'],
      0, jeton('--porteur-0'), 1, jeton('--porteur-1'), 2, jeton('--porteur-2'), 3, jeton('--porteur-3'),
      10, jeton('--porteur-0'), 11, jeton('--porteur-1'), 12, jeton('--porteur-2'), 13, jeton('--porteur-3'),
      -1, jeton('--porteur-soi'), -2, jeton('--plusieurs-2'), -3, jeton('--plusieurs-3'), -4, jeton('--plusieurs-4'), jeton('--donnees-sans')]);
    COMP.communes.forEach((code, i) => {
      const v = pol.par_commune[i];
      let p = -9;
      if (Array.isArray(v)) p = -Math.min(v.length, 4);
      else if (v === 0) p = -1;
      else if (pol.couleurs[String(v)] != null) { const s = pol.couleurs[String(v)]; p = s < COMP.teintes ? s : 10 + (s % COMP.teintes); }
      carte.setFeatureState({ source: 'communes', id: code }, { p, eteint: false, loi: loi.has(i) });
    });
    carte.setFilter('secret', ['in', ['get', 'code'], ['literal', []]]);
  } else if (c) {
    carte.setPaintProperty('aplat', 'fill-color', ['match', ['feature-state', 'k'], ...c.classes.flatMap((k, i) => [i, teinte(k.teinte)]), jeton('--donnees-sans')]);
    const secrets = [];
    for (const code of COMMUNES.keys()) {
      const v = c.valeurs?.[code];
      if (v?.m) secrets.push(code);
      carte.setFeatureState({ source: 'communes', id: code }, { k: v?.k ?? null, eteint: etat.classe != null && v?.k !== etat.classe });
    }
    carte.setFilter('secret', ['in', ['get', 'code'], ['literal', secrets]]);
  }
  const vis = (id, oui) => carte.setLayoutProperty(id, 'visibility', oui ? 'visible' : 'none');
  vis('epci', $('#calque-epci').checked);
  carte.setFilter('selection', ['==', ['get', 'code'], COMMUNES.has(etat.s) ? etat.s : '']);
  carte.setFilter('comparaison', ['in', ['get', 'code'], ['literal', etat.cmp]]);
  carte.setFilter('principal', ['==', ['get', 'code'], etat.l.startsWith('e:') ? etat.l.slice(2) : '']);
  carte.setFilter('principal-commune', ['==', ['get', 'code'], etat.l.startsWith('c:') ? etat.l.slice(2) : '']);
  // Lieux de la question : les organismes nommés par la question ; les mairies seulement à l'échelle d'une intercommunalité.
  const types = new Set((question().lieux ?? []).flatMap((l) => l.organismes ?? []));
  const zone = codesDuLieu(etat.l);
  if (!zone) types.delete('mairie');
  // `match` plutôt que `in` : dans un `all`, MapLibre lirait `in` dans son ancienne syntaxe de filtres.
  const dans = (cle, liste) => (liste.length ? ['match', ['get', cle], liste, true, false] : false);
  const filtreLieux = ['all', dans('k', [...types])];
  if (zone) filtreLieux.push(dans('c', zone));
  carte.setFilter('lieux', $('#calque-lieux').checked && !acteurs ? filtreLieux : ['==', ['get', 'k'], '']);
  carte.setFilter('lieu-ouvert', ['==', ['get', 'id'], etat.lieu ?? '']);
  const l = LIEUX.find((x) => x.id === etat.lieu);
  carte.setFilter('ressort', ['in', ['get', 'code'], ['literal', l?.r ?? []]]);
  rendreSurvol();
}

function rendreSurvol() {
  if (!pret) return;
  carte.setFilter('survol', ['==', ['get', 'code'], survole ?? '']);
  const b = $('#survol');
  if (!survole) { b.innerHTML = ''; return; }
  const p = COMMUNES.get(survole);
  if (etat.d === 'acteurs') {
    const pol = COMP.politiques.find((x) => x.id === etat.pol);
    b.innerHTML = `<b>${esc(p.nom)}</b><br>${esc(pol.titre)} : ${esc(porteursIci(survole, pol).map((x) => x.nom).join(', ') || 'aucune structure ne la déclare ici dans le registre')}`;
  } else {
    const v = valeurDe(survole);
    b.innerHTML = `<b>${esc(p.nom)}</b> <span class="legende">${esc(EPCI[p.epci]?.nom ?? '')}</span><br>${esc(couche()?.titre ?? '')} : <b class="num">${esc(texteValeur(v))}</b> ${v?.m ? '' : esc(unite())}`;
  }
  // Mise en évidence partout : la ligne du tableau et la barre de la répartition s'allument aussi.
  $$('[data-code]').forEach((el) => el.classList.toggle('allume', el.dataset.code === survole));
}
function rendreEchelle() { $('#echelle').textContent = 'Contours : IGN (communes de la Côte-d\'Or). Aucun fond de plan dans la maquette.'; }

// Navigation au clavier : flèche = commune voisine la plus proche dans cette direction ; Entrée = entrer ; Échap = effacer.
function voisinDans(code, dx, dy) {
  const o = COMMUNES.get(code)?.centre;
  if (!o) return null;
  let meilleur = null, score = Infinity;
  for (const p of COMMUNES.values()) {
    if (p.code === code || !p.centre) continue;
    const vx = p.centre[0] - o[0], vy = (p.centre[1] - o[1]) * 1.48; // 1,48 : rapport des degrés à 47° de latitude
    const d = Math.hypot(vx, vy), cos = (vx * dx + vy * dy) / d;
    if (cos < 0.5) continue;
    const s = d * (2 - cos);
    if (s < score) { score = s; meilleur = p.code; }
  }
  return meilleur;
}
function clavierCarte(e) {
  const dirs = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] };
  if (dirs[e.key]) {
    e.preventDefault();
    const depart = COMMUNES.has(etat.s) ? etat.s : '21231';
    const v = voisinDans(depart, ...dirs[e.key]);
    if (v) { agir('selection', v); annoncer(`${nomDe(v)} : ${texteValeur(valeurDe(v))} ${valeurDe(v)?.m ? '' : unite()}`); if (!carte.getBounds().contains(COMMUNES.get(v).centre)) carte.panTo(COMMUNES.get(v).centre, { duration: sansMouvement() ? 0 : 300 }); }
  } else if (e.key === 'Enter' && COMMUNES.has(etat.s)) { agir('entrer', `c:${etat.s}`); annoncer(`Lieu principal : ${nomDe(etat.s)}.`); }
  else if (e.key === '+' || e.key === '=') carte.zoomIn();
  else if (e.key === '-') carte.zoomOut();
}
const annoncer = (t) => { $('#annonce').textContent = t; };

// ------------------------------------------------------------------ bandeau de contexte
function filDuLieu() {
  const fil = [{ nom: 'France', l: null }, { nom: 'Bourgogne-Franche-Comté', l: null }, { nom: 'Côte-d\'Or', l: 'd:21' }];
  const code = etat.l.slice(2);
  if (etat.l.startsWith('e:')) fil.push({ nom: EPCI[code].nom, l: etat.l });
  if (etat.l.startsWith('c:')) fil.push({ nom: EPCI[COMMUNES.get(code).epci].nom, l: `e:${COMMUNES.get(code).epci}` }, { nom: nomDe(code), l: etat.l });
  return fil;
}
function rendreEntete() {
  const fil = filDuLieu();
  $('#ariane').innerHTML = fil.map((x, i) => i === fil.length - 1 ? `<li aria-current="location">${esc(x.nom)}</li>`
    : x.l ? `<li><button data-lieu="${x.l}">${esc(x.nom)}</button></li>` : `<li>${esc(x.nom)}</li>`).join('');
  $$('#dispositions button').forEach((b) => { b.setAttribute('aria-selected', b.dataset.d === etat.d); b.tabIndex = b.dataset.d === etat.d ? 0 : -1; });
  $('#disposition-mobile').value = etat.d;
  const c = couche();
  $('#periode').innerHTML = etat.d === 'acteurs' ? `Registre des groupements : <b>BANATIC</b>` : `Période : <b>${esc(c?.periode ?? '—')}</b>`;
  $('#compare-libelle').textContent = { semblables: 'communes semblables', voisines: 'communes voisines', epci: 'son intercommunalité' }[etat.compare];
  $('#bascule-archi').setAttribute('aria-pressed', etat.archi);
  document.body.classList.toggle('archi', etat.archi);
  document.body.dataset.d = etat.d;
  $('#question-mobile').innerHTML = QUESTIONS.map((q) => `<option value="${q.theme}|${q.id}" ${q.theme === etat.t && q.id === etat.q ? 'selected' : ''}>${esc(THEMES[q.theme])} · ${esc(q.nom)}</option>`).join('');
}

// ------------------------------------------------------------------ rail : thèmes, questions, couches, lentilles
function rendreRail() {
  $('#themes').innerHTML = Object.keys(THEMES).filter((t) => A.themes[t]).map((t) => {
    const c0 = A.couches[A.themes[t][0].couches[0]];
    const sw = c0?.classes?.[3] ? teinte(c0.classes[3].teinte) : jeton('--encre-3');
    return `<button class="at-puce" role="radio" aria-checked="${t === etat.t}" data-theme="${t}"><i style="background:${sw}"></i>${esc(THEMES[t])}</button>`;
  }).join('');
  $('#questions').innerHTML = A.themes[etat.t].map((q) => {
    const ici = q.id === etat.q;
    return `<li class="question"><button role="radio" aria-checked="${ici}" data-question="${q.id}">${esc(q.nom)}</button>${ici ? `
      <p class="question__texte">${esc(q.question)}</p>
      <ul class="couches" role="radiogroup" aria-label="Couche de la carte">${q.couches.filter((c) => A.couches[c]).map((c) => `
        <li><label><input type="radio" name="couche" value="${c}" ${c === etat.c ? 'checked' : ''}> ${esc(A.couches[c].titre)}</label></li>`).join('')}</ul>` : ''}</li>`;
  }).join('');
  const acteurs = etat.d === 'acteurs';
  $('#lentilles').innerHTML = [
    `<li class="lentille"><button aria-pressed="${acteurs}" data-lentille="competences">Compétences <small>qui tient quoi</small></button></li>`,
    `<li class="lentille"><button aria-disabled="true" title="À construire : comptes des collectivités (S369, S370 chargées)">Finances <small>cycle 3</small></button></li>`,
    `<li class="lentille"><button aria-disabled="true" title="À construire : Géorisques, arrêtés de catastrophe naturelle">Risques <small>cycle 3</small></button></li>`
  ].join('');
  $('#politiques').hidden = !acteurs;
  if (acteurs) $('#liste-politiques').innerHTML = COMP.politiques.map((p) => `<li class="question"><button role="radio" aria-checked="${p.id === etat.pol}" data-politique="${p.id}">${esc(p.titre)}</button></li>`).join('');
}

// ------------------------------------------------------------------ légende
function rendreLegende() {
  const L = $('#legende');
  if (etat.d === 'acteurs') {
    const pol = COMP.politiques.find((p) => p.id === etat.pol);
    const comptes = new Map();
    COMP.communes.forEach((code, i) => { const v = pol.par_commune[i]; if (!Array.isArray(v) && v !== 0 && v != null) comptes.set(v, (comptes.get(v) ?? 0) + 1); });
    const top = [...comptes].sort((a, b) => b[1] - a[1]).slice(0, 6);
    const multi = pol.par_commune.filter(Array.isArray).length, soi = pol.par_commune.filter((v) => v === 0).length, nonDecl = pol.par_commune.filter((v) => v == null).length;
    L.innerHTML = `<div class="at-legende__titre">${esc(pol.titre)}</div><p>Qui exerce la compétence (${esc(pol.pivot)}) dans chaque commune.</p>
      ${top.map(([k, n]) => { const s = pol.couleurs[String(k)] ?? 0; return `<div class="at-legende__ligne"><span class="at-legende__case" style="background:var(--porteur-${s % 4})"></span>${esc(COMP.porteurs[k]?.nom)}<span class="at-legende__compte">${n}</span></div>`; }).join('')}
      ${multi ? `<div class="at-legende__ligne"><span class="at-legende__case" style="background:var(--plusieurs-3)"></span>Plusieurs structures<span class="at-legende__compte">${multi}</span></div>` : ''}
      ${soi ? `<div class="at-legende__ligne"><span class="at-legende__case" style="background:var(--porteur-soi)"></span>La commune elle-même<span class="at-legende__compte">${soi}</span></div>` : ''}
      ${nonDecl ? `<div class="at-legende__ligne"><span class="at-legende__case" style="background:var(--donnees-sans)"></span>Aucune structure déclarée<span class="at-legende__compte">${nonDecl}</span></div>` : ''}
      <p>Les couleurs distinguent des structures voisines et ne disent rien d'autre. Source : BANATIC (S342) ; d'après la loi quand aucun groupement ne la déclare.</p>`;
    return;
  }
  const c = couche();
  if (!c) { L.innerHTML = '<p>Couche non publiée.</p>'; return; }
  const secrets = (c.etats ?? []).map((e) => `<div class="at-legende__ligne"><span class="at-legende__case case-hachure"></span>${esc(e.mot)}<span class="at-legende__compte">${e.n}</span></div>`).join('');
  L.innerHTML = `<div class="at-legende__titre">${esc(c.titre)}</div><div class="legende">${esc(c.unite)} · ${esc(c.periode)}</div>
    ${c.classes.map((k, i) => `<div class="at-legende__ligne" role="button" tabindex="0" data-classe="${i}" aria-pressed="${etat.classe === i}"><span class="at-legende__case" style="background:${teinte(k.teinte)}"></span>${esc(k.libelle)}<span class="at-legende__compte">${k.n}</span></div>`).join('')}
    ${secrets}<p>Source : ${esc(c.source)}. Cliquer une classe allume ses communes.</p>`;
}

// ------------------------------------------------------------------ panneau
const chiffre = (lieu, v, soi) => `<div class="chiffre ${soi ? 'soi' : ''}"><div class="chiffre__lieu">${esc(lieu)}</div>
  <div class="chiffre__valeur num">${esc(v ? (v.m ? '—' : v.t) : '—')}</div><div class="chiffre__unite">${v?.m ? esc(v.m) : v ? esc(unite()) : 'pas encore disponible'}</div></div>`;
function enteteTerritoire(code) {
  const p = COMMUNES.get(code), f = A.fiches[code], e = EPCI[p.epci];
  const dedans = etat.l === `c:${code}`;
  return `<div class="panneau__tete">
    <div><div class="surtitre">Commune · ${esc(e?.nom ?? '')}</div><h2>${esc(p.nom)}</h2></div>
    <div class="panneau__actions">${dedans ? '' : `<button class="at-btn at-btn--principal petit" data-entrer="c:${code}">Entrer</button>`}
      <button class="at-btn at-btn--discret petit" data-comparer="${code}" aria-pressed="${etat.cmp.includes(code)}">${etat.cmp.includes(code) ? 'Comparé' : 'Comparer'}</button></div>
    <div class="panneau__meta"><span><b class="num">${nombre.format(p.population)}</b> habitants${A.population_millesime ? ` (${esc(A.population_millesime)})` : ''}</span>${f?.groupe ? `<span>${esc(f.groupe.split(',')[0])}</span>` : ''}</div></div>`;
}
function synthese(code) {
  const p = COMMUNES.get(code), c = couche();
  return `<section data-zone="synthese"><div class="niveau"><span class="niveau__num">① Synthèse</span></div>
    <p class="phrase">${esc(phraseSynthese(code))}</p>
    <div class="chiffres">${chiffre(p.nom, valeurDe(code), true)}${chiffre(EPCI[p.epci]?.nom ?? 'Intercommunalité', valeurDe(p.epci))}${chiffre('Côte-d\'Or', valeurDe('21'))}</div>
    <div class="nature"><span class="at-badge at-badge--fiable">Statistique publique</span><span class="legende">${esc(c?.source ?? '')}, ${esc(c?.periode ?? '')} · nature de la valeur : mesurée par le producteur</span></div></section>`;
}
function explication(code) {
  const f = A.fiches[code];
  if (!f) return `<section data-zone="explication"><div class="niveau"><span class="niveau__num">② Explication</span></div>
    <p class="etat-indispo">La fiche complète de ${esc(nomDe(code))} n'est pas embarquée dans la maquette (37 fiches le sont : les communes de la CC du Montbardois, Dijon et les trois semblables de Montbard). Sur le site, elle serait chargée ici, la vue précédente restant affichée, estompée, jusqu'à son arrivée.</p></section>`;
  const theme = { population: 'demographie', cohesion: 'revenus', logement: 'logement', services: 'services', economie: 'economie', environnement: 'environnement', institutions: 'finances' }[etat.t];
  const lignes = (f.enjeux ?? []).flatMap((e) => e.lignes).filter((l) => l.connue && (!theme || (l.theme ?? '').startsWith(theme.slice(0, 5))));
  const ecarts = lignes.length ? lignes : (f.enjeux ?? []).flatMap((e) => e.lignes).filter((l) => l.connue).slice(0, 4);
  return `<section data-zone="explication"><div class="niveau"><span class="niveau__num">② Explication</span></div>
    <h3>Par rapport aux communes semblables</h3>
    <p class="legende">${esc(f.groupe ?? '')} (${nombre.format(f.groupe_taille ?? 0)} communes)</p>
    <ul class="lignes">${ecarts.slice(0, 5).map((l) => `<li class="${l.ecart ? 'ecart' : ''}">${esc(l.texte)}</li>`).join('')}</ul>
    ${serieSvg(code, 360, 92)}</section>`;
}
function exploration() {
  const c = couche();
  return `<section><details class="exploration" data-zone="exploration"><summary>③ Exploration : méthode, sources, limites</summary>
    <ul>${(c?.methode ?? []).map((m) => `<li>${esc(m)}</li>`).join('')}</ul>
    <p>Source : ${esc(c?.source)} · millésime ${esc(c?.periode)} · fiche de l'indicateur : ${esc(c?.fiche ?? 'sans fiche')} · ${c?.classes?.length ?? 0} classes, établies sur les ${nombre.format(COMMUNES.size)} communes de la Côte-d'Or.</p>
    <p>Sur le site, ce lien mènera à la page « Sources et méthode » de la source et de l'indicateur (espace ES-SM) ; la maquette n'en a pas.</p></details></section>`;
}
const NON_DECLARE = '<span class="non-declare">Aucune structure ne la déclare ici dans le registre</span>';
function porteursIci(code, pol) {
  const i = INDEX_COMP.get(code);
  if (i == null) return [];
  // null : aucune structure ne déclare la compétence dans le registre (état « non déclaré », jamais deviné).
  if (pol.par_commune[i] == null) return [];
  return [pol.par_commune[i]].flat().map((k) => ({ ...COMP.porteurs[k], k, loi: (pol.loi ?? []).includes(i), fondement: pol.fondements?.[String(k)] }));
}
function troisQuestions(code) {
  const q = question();
  const pols = (q.politiques ?? []).map((id) => COMP.politiques.find((p) => p.id === id)).filter(Boolean);
  return `<div class="trois" data-zone="decisions">
    <button data-trois="ou">Où ?<small>Les communes de la même classe</small></button>
    <button data-trois="pourquoi">Pourquoi ?<small>Écarts et évolution</small></button>
    <button data-trois="decisions">Quelles décisions ?<small>Qui peut agir, avec quoi</small></button></div>
    <div id="trois-reponse">${pols.length ? `<ul class="decisions">${pols.map((p) => `<li><b>${esc(p.titre)}</b>${porteursIci(code, p).map((x) => `${esc(x.nom)}${x.loi ? ' <small>(d\'après la loi)</small>' : ''}`).join(' ; ') || NON_DECLARE}<br><small>${esc(x0(p))}</small></li>`).join('')}</ul>` : '<p class="legende">Cette question ne renvoie pas encore à une compétence du registre.</p>'}
    ${(q.lieux ?? []).map((l) => `<p class="legende"><b>${esc(l.role)}</b> : ${esc(l.pourquoi)}</p>`).join('')}</div>`;
}
const x0 = (p) => `${p.pivot} ; montré sans recommandation : Atlas dit qui peut agir, pas ce qu'il faut faire.`;

function panneauExplorer(code) {
  return enteteTerritoire(code) + synthese(code) + explication(code) + exploration() + troisQuestions(code);
}
// Diagnostiquer et comparer : répartition synchronisée avec la carte, tableau des territoires choisis, série.
function repartitionSvg(code) {
  const c = couche();
  if (!c?.classes?.length) return '';
  const w = 560, h = 120, n = c.classes.length, max = Math.max(...c.classes.map((k) => k.n));
  const bw = (w - 20) / n, k0 = valeurDe(code)?.k;
  const barres = c.classes.map((k, i) => {
    const bh = Math.round((k.n / max) * (h - 34)), x = 10 + i * bw;
    return `<g class="barre" role="button" tabindex="0" data-classe="${i}" aria-pressed="${etat.classe === i}" aria-label="${esc(k.libelle)} : ${k.n} communes">
      <rect x="${x + 2}" y="${h - 20 - bh}" width="${bw - 4}" height="${bh}" rx="3" fill="${teinte(k.teinte)}"></rect>
      <text x="${x + bw / 2}" y="${h - 6}" text-anchor="middle">${esc(k.libelle.replace('De ', '').replace(' à moins de ', '–'))}</text>
      <text x="${x + bw / 2}" y="${h - 24 - bh}" text-anchor="middle">${k.n}</text>
      ${k0 === i ? `<line class="repere" x1="${x + 4}" x2="${x + bw - 4}" y1="${h - 18}" y2="${h - 18}"></line>` : ''}</g>`;
  }).join('');
  return `<svg class="graphe" viewBox="0 0 ${w} ${h}" role="group" aria-label="Répartition des ${nombre.format(COMMUNES.size)} communes par classe">${barres}</svg>
    <p class="legende">Communes de la Côte-d'Or par classe ; le trait orange marque la classe de ${esc(nomDe(code))}. Cliquer une barre allume ses communes sur la carte ; survoler une commune allume sa ligne du tableau.</p>`;
}
function territoiresCompares(code) {
  const p = COMMUNES.get(code), f = A.fiches[code];
  const autour = etat.compare === 'voisines' ? (f?.voisines ?? []).map((v) => v.code) : etat.compare === 'epci' ? membres(p.epci) : (f?.semblables?.communes ?? []).map((s) => s.code);
  return [...new Set([code, ...etat.cmp, ...autour])].filter((c) => COMMUNES.has(c));
}
let tri = { cle: 'nom', sens: 1 }; // par nom d'abord : aucun classement que l'utilisateur n'a pas demandé (RG20)
function tableauCompare(code) {
  const lignes = territoiresCompares(code).map((c) => ({ code: c, nom: nomDe(c), v: valeurDe(c) }));
  lignes.sort((a, b) => tri.cle === 'nom' ? a.nom.localeCompare(b.nom, 'fr') * tri.sens : ((a.v?.v ?? -Infinity) - (b.v?.v ?? -Infinity)) * tri.sens);
  const p = COMMUNES.get(code);
  return `<section data-zone="tableau"><h3>Territoires comparés <span class="legende">(${esc($('#compare-libelle').textContent)}${etat.cmp.length ? ` et ${etat.cmp.length} ajoutée(s) par Maj + clic` : ''})</span></h3>
    <table class="at-tableau compact"><thead><tr><th><button data-tri="nom">Territoire</button></th><th><button data-tri="v">${esc(couche()?.titre ?? '')}</button></th></tr></thead><tbody>
    ${lignes.map((l) => `<tr data-code="${l.code}" class="${l.code === code ? 'soi' : ''}"><td>${esc(l.nom)}</td><td class="num">${esc(texteValeur(l.v))}</td></tr>`).join('')}
    <tr><td>${esc(EPCI[p.epci]?.nom ?? '')}</td><td class="num">${esc(texteValeur(valeurDe(p.epci)))}</td></tr>
    <tr><td>Côte-d'Or</td><td class="num">${esc(texteValeur(valeurDe('21')))}</td></tr></tbody></table>
    <p class="legende">Aucun classement : l'ordre suit la colonne choisie par l'utilisateur. ${esc(unite())}.</p></section>`;
}
function serieSvg(code, w = 560, h = 130) {
  const S = A.serie_population, ys = S.valeurs[code];
  if (!ys) return '';
  const an = S.annees, [a0, a1] = etat.an ?? [an[0], an[an.length - 1]];
  const pts = an.map((a, i) => [a, ys[i]]).filter(([a, y]) => a >= a0 && a <= a1 && y != null);
  if (pts.length < 2) return '<p class="legende">Trop peu d\'années dans la période choisie.</p>';
  const ymin = Math.min(...pts.map((p) => p[1])) * 0.96, ymax = Math.max(...pts.map((p) => p[1])) * 1.02;
  const X = (a) => 34 + ((a - a0) / (a1 - a0 || 1)) * (w - 44), Y = (y) => h - 18 - ((y - ymin) / (ymax - ymin || 1)) * (h - 30);
  const d = pts.map(([a, y], i) => `${i ? 'L' : 'M'}${X(a).toFixed(1)} ${Y(y).toFixed(1)}`).join('');
  const der = pts[pts.length - 1], pre = pts[0];
  return `<figure data-zone="serie" style="margin:12px 0 0"><svg class="graphe" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(S.titre)} : ${pre[0]} ${nombre.format(pre[1])}, ${der[0]} ${nombre.format(der[1])}">
    <line x1="34" x2="${w - 10}" y1="${h - 18}" y2="${h - 18}" stroke="var(--filet)"></line>
    <path d="${d}" fill="none" stroke="var(--donnees-seq-4)" stroke-width="2"></path>
    ${pts.map(([a, y]) => `<circle cx="${X(a)}" cy="${Y(y)}" r="2.5" fill="var(--donnees-seq-4)"><title>${a} : ${nombre.format(y)} habitants</title></circle>`).join('')}
    <text x="34" y="${h - 4}">${pre[0]}</text><text x="${w - 10}" y="${h - 4}" text-anchor="end">${der[0]}</text>
    <text x="30" y="${Y(pre[1]) + 4}" text-anchor="end">${nombre.format(pre[1])}</text><text x="${X(der[0])}" y="${Y(der[1]) - 6}" text-anchor="end">${nombre.format(der[1])}</text></svg>
    <figcaption class="legende">${esc(S.titre)}, ${esc(nomDe(code))} (${esc(S.source)}). La frise du bas règle la période.</figcaption></figure>`;
}
function panneauDiagnostiquer(code) {
  return enteteTerritoire(code) + synthese(code) + `<section data-zone="repartition"><div class="niveau"><span class="niveau__num">② Explication</span></div><h3>Où se situe ${esc(nomDe(code))}</h3>${repartitionSvg(code)}</section>`
    + tableauCompare(code) + `<section>${serieSvg(code)}</section>` + exploration();
}

// Acteurs : fiche d'institution (CC du Montbardois) et lentille compétences.
// La maquette n'embarque que la fiche du Montbardois : pour une autre institution, elle le dit au lieu d'en montrer une autre.
function panneauInstitutionAbsente(code) {
  const e = EPCI[code];
  return `<div class="panneau__tete"><div><div class="surtitre">Intercommunalité</div><h2>${esc(e?.nom ?? code)}</h2></div>
    <div class="panneau__actions">${e ? `<button class="at-btn at-btn--principal petit" data-entrer="e:${esc(code)}">Entrer</button>` : ''}</div></div>
    <section><p class="etat-indispo">Cette maquette n'embarque que la fiche de la CC du Montbardois. Dans Atlas, chaque intercommunalité aura la sienne, tirée des mêmes registres.</p></section>`;
}
function panneauInstitution() {
  const e = EPCI['242101491'], F = A.fiche_epci;
  const exerce = COMP.politiques.filter((p) => porteursIci('21425', p).some((x) => x.id === 'g:242101491'));
  const rel = ACT.reseau.relations, noms = { ...ACT.noms, ...Object.fromEntries(Object.entries(ACT.reseau.nommes ?? {}).map(([k, v]) => [k, v.nom])), ...Object.fromEntries(Object.entries(ACT.acteurs).filter(([, v]) => v.nom).map(([k, v]) => [k, v.nom])) };
  const parType = {};
  for (const r of rel) (parType[r.type] ??= []).push(r);
  const TYPES = { exerce_pour: 'Exerce pour les communes', membre: 'Est membre de', present: 'Présent sur le territoire', preside: 'Préside', competences_propres: 'Compétences propres', subventionne: 'Subventionne', controle_legalite: 'Contrôle de légalité', controle_comptes: 'Contrôle des comptes', comptable: 'Comptable public', percoit: 'Perçoit', exploite: 'Exploite' };
  const nom = (id) => (id?.startsWith('p:') ? 'Élu (voir la fiche du conseil)' : noms[id] ?? EPCI[id?.slice(2)]?.nom ?? COMMUNES.get(id?.slice(2))?.nom ?? id);
  return `<div class="panneau__tete"><div><div class="surtitre">Institution · Communauté de communes</div><h2>${esc(e.nom)}</h2></div>
    <div class="panneau__actions">${etat.l === 'e:242101491' ? '' : '<button class="at-btn at-btn--principal petit" data-entrer="e:242101491">Entrer</button>'}</div>
    <div class="panneau__meta"><span><b class="num">${nombre.format(e.population)}</b> habitants</span><span><b>${e.communes}</b> communes membres</span><span>SIREN ${esc(e.code)}</span></div></div>
    <section data-zone="institution"><div class="niveau"><span class="niveau__num">① Synthèse</span></div>
    <p class="phrase">${esc(F.resume?.[0] ?? '')} Elle exerce ${exerce.length} des ${COMP.politiques.length} compétences suivies ici, pour ses ${e.communes} communes.</p>
    <ul class="decisions">${exerce.map((p) => `<li><b><button class="lien-politique" data-politique="${p.id}">${esc(p.titre)}</button></b><small>${esc(p.pivot)} · source : BANATIC (S342)</small></li>`).join('') || '<li>Aucune compétence du registre n\'est déclarée.</li>'}</ul></section>
    <section><div class="niveau"><span class="niveau__num">② Explication : ses relations</span></div>
    <p class="legende">${rel.length} relations, chacune avec sa source et son degré de certitude : ● registre public · § loi · ◐ déclarée · ≈ déduite · ? incertaine. Cliquer une structure allume son périmètre.</p>
    ${Object.entries(parType).sort((a, b) => b[1].length - a[1].length).map(([t, rs]) => `<details class="groupe-relations" ${t === 'exerce_pour' ? 'open' : ''}><summary>${esc(TYPES[t] ?? t)} (${rs.length})</summary>
      <ul class="relations">${rs.slice(0, 14).map((r) => `<li><span class="certitude" data-c="${r.certitude}" title="${esc(CERTITUDE[r.certitude]?.[1] ?? r.certitude)}">${CERTITUDE[r.certitude]?.[0] ?? '·'}</span>
        <span>${r.de?.startsWith('s:') || r.vers?.startsWith('s:') ? `<button data-structure="${esc(r.de?.startsWith('s:') ? r.de : r.vers)}">${esc(nom(r.de))} → ${esc(nom(r.vers))}</button>` : `${esc(nom(r.de))} → ${esc(nom(r.vers))}`}
        <br><small class="legende">${esc(r.texte ?? '')} · ${esc(r.source === 'droit' ? r.fondement ?? 'loi' : `source ${r.source}`)}</small></span></li>`).join('')}${rs.length > 14 ? `<li><span></span><small class="legende">et ${rs.length - 14} autres</small></li>` : ''}</ul></details>`).join('')}</section>
    <section><details class="exploration"><summary>③ Exploration : méthode</summary><ul>${COMP.methode.map((m) => `<li>${esc(m)}</li>`).join('')}</ul></details></section>`;
}
function panneauCompetencesCommune(code) {
  const p = COMMUNES.get(code);
  return enteteTerritoire(code) + `<section data-zone="decisions"><div class="niveau"><span class="niveau__num">① Qui tient quoi à ${esc(p.nom)}</span></div>
    <ul class="decisions">${COMP.politiques.map((pol) => `<li style="border-color:${pol.id === etat.pol ? 'var(--action)' : 'var(--filet-fort)'}"><b><button class="lien-politique" data-politique="${pol.id}">${esc(pol.titre)}</button></b>
      ${porteursIci(code, pol).map((x) => `${esc(x.nom)}${x.loi ? ' <small>(d\'après la loi)</small>' : ''}${x.page?.type === 'epci' ? ` <button class="lien-fiche" data-institution="${esc(x.id)}">(fiche)</button>` : ''}`).join(' ; ') || NON_DECLARE}
      <br><small>${esc(pol.pivot)}${porteursIci(code, pol).some((x) => x.fondement) ? ` · ${esc(porteursIci(code, pol).find((x) => x.fondement).fondement)}` : ''}</small></li>`).join('')}</ul></section>`
    + `<section><p class="legende">D'après le registre des groupements (BANATIC, S342) ; une compétence sans groupement déclaré est donnée d'après la loi. La fiche de la CC du Montbardois est embarquée dans la maquette ; les autres institutions le seraient sur le site.</p></section>`;
}
function panneauPreparer() {
  return `<div class="panneau__tete"><div><div class="surtitre">Préparer une décision</div><h2>Avec un compte</h2></div></div>
    <section class="permission"><p><b>Préparer garde des options, des critères et des pièces dans un dossier.</b> Garder des données demande un compte : c'est la seule chose qui en demande un (arbitrage A1). L'atelier ouvre au cycle 2, avec ProConnect.</p>
    <p>Sans compte, tout le reste de la salle reste ouvert :</p><ul><li>explorer et diagnostiquer, avec la comparaison ;</li><li>exporter la carte avec sa légende et sa source, ou le tableau ;</li><li>copier le lien de la vue : il garde le lieu, la question, la couche et la sélection.</li></ul>
    <p class="legende">Dans l'atelier, les options et les poids viennent de l'utilisateur et restent dans son dossier ; Atlas ne classe pas les options à sa place (arbitrage B1).</p>
    <button class="at-btn at-btn--secondaire" data-d="explorer">Revenir à Explorer</button></section>`;
}
function panneauLieu(l) {
  const t = TYPES_LIEUX[l.k] ?? {};
  return `<div class="panneau__tete"><div><div class="surtitre">${esc(A.lieux.familles[t.famille]?.nom ?? 'Lieu')}</div><h2>${esc(l.n)}</h2></div>
    <div class="panneau__actions"><button class="at-btn at-btn--discret petit" data-effacer>Fermer</button></div>
    <div class="panneau__meta"><span>${esc(nomDe(l.c))}</span>${l.r ? `<span><b>${l.r.length}</b> communes dans son ressort</span>` : ''}</div></div>
    <section><p class="phrase">${esc(t.mission ?? '')}</p>${l.r ? '<p class="legende">Son ressort est souligné en orange sur la carte.</p>' : ''}
    <p class="legende">Lieu publié par la chaîne (annuaire de l'administration et registres), position contrôlée contre la commune déclarée. Une famille, une couleur.</p></section>`;
}
function rendrePanneau() {
  const C = $('#contenu');
  const lieu = LIEUX.find((x) => x.id === etat.lieu);
  let html;
  if (lieu) html = panneauLieu(lieu);
  else if (etat.d === 'preparer') html = panneauPreparer();
  else if (etat.d === 'acteurs') html = COMMUNES.has(etat.s) ? panneauCompetencesCommune(etat.s)
    : String(etat.s ?? '').startsWith('e:') && etat.s !== 'e:242101491' ? panneauInstitutionAbsente(etat.s.slice(2))
    : etat.s === 'e:242101491' || etat.l === 'e:242101491' ? panneauInstitution()
    : `<section><p class="etat-indispo">Choisir une commune ou une intercommunalité pour voir qui exerce quoi.</p></section>`;
  else if (COMMUNES.has(etat.s)) html = etat.d === 'diagnostiquer' ? panneauDiagnostiquer(etat.s) : panneauExplorer(etat.s);
  else html = `<div class="panneau__tete"><div><div class="surtitre">${esc(THEMES[etat.t])}</div><h2>${esc(question().nom)}</h2></div></div>
    <section><p class="phrase">${esc(question().question)}</p><p class="etat-indispo">Choisir une commune sur la carte (clic, ou flèches du clavier), ou la chercher (Ctrl K).</p></section>`;
  C.innerHTML = html;
  marquerArchi();
}

// ------------------------------------------------------------------ frise du temps
function rendreFrise() {
  const an = A.serie_population.annees;
  const [a0, a1] = etat.an ?? [an[0], an[an.length - 1]];
  const iA = an.indexOf(a0), iB = an.indexOf(a1);
  $('#frise').innerHTML = `<span class="num">${a0}</span><input type="range" min="0" max="${an.length - 1}" value="${iA}" id="frise-a" aria-label="Début de la période">
    <input type="range" min="0" max="${an.length - 1}" value="${iB}" id="frise-b" aria-label="Fin de la période"><span class="num">${a1}</span>`;
  $('#frise-note').textContent = etat.d === 'acteurs' ? 'Les compétences sont celles du registre en vigueur ; leur historique n\'est pas encore gardé (modèle bitemporel, cycle 1).'
    : `La carte montre ${couche()?.periode ?? '—'}, seul millésime publié pour cette couche ; la frise règle les séries (recensements, ${an[0]}-${an[an.length - 1]}).`;
}

// ------------------------------------------------------------------ recherche (index statique)
const INDEX = [
  ...[...COMMUNES.values()].map((c) => ({ type: 'Commune', nom: c.nom, detail: EPCI[c.epci]?.nom ?? '', act: () => { agir('selection', c.code); agir('entrer', `c:${c.code}`); } })),
  ...Object.values(EPCI).map((e) => ({ type: 'Intercommunalité', nom: e.nom, detail: `${e.communes} communes`, act: () => { agir('selection', e.code === '242101491' ? 'e:242101491' : etat.s); agir('entrer', `e:${e.code}`); } })),
  ...QUESTIONS.map((q) => ({ type: 'Question', nom: q.nom, detail: THEMES[q.theme], act: () => agir('question', [q.theme, q.id]) }))
];
const normal = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/\bst\b/g, 'saint').replace(/[-']/g, ' ');
let resultats = [], actif = -1;
function chercher(t) {
  const n = normal(t.trim());
  resultats = n.length < 2 ? [] : INDEX.filter((x) => normal(x.nom).includes(n)).sort((a, b) => normal(a.nom).indexOf(n) - normal(b.nom).indexOf(n)).slice(0, 9);
  actif = resultats.length ? 0 : -1;
  const L = $('#resultats');
  L.hidden = !resultats.length && n.length < 2;
  L.innerHTML = resultats.length ? resultats.map((r, i) => `<li class="at-recherche__option" role="option" id="r${i}" aria-selected="${i === actif}" data-i="${i}"><span>${esc(r.nom)}</span><small>${esc(r.type)} · ${esc(r.detail)}</small></li>`).join('')
    : n.length >= 2 ? '<li class="at-recherche__option" role="option" aria-disabled="true"><span>Aucun lieu ni question</span><small>Les adresses (BAN) et les institutions seront dans l\'index du site</small></li>' : '';
  $('#champ-recherche').setAttribute('aria-expanded', !L.hidden);
}
function choisir(i) { const r = resultats[i]; if (!r) return; $('#champ-recherche').value = ''; $('#resultats').hidden = true; r.act(); annoncer(`${r.type} : ${r.nom}`); }

// ------------------------------------------------------------------ architecture : chaque zone montre son module
function marquerArchi() {
  $$('[data-zone]').forEach((el) => {
    const z = ARCHI.zones[el.dataset.zone], m = z && ARCHI.modules.find((x) => x.id === z.module);
    if (m) el.dataset.archi = `${m.id} · ${m.nom}`;
  });
}
function ficheArchi(el, x, y) {
  const z = ARCHI.zones[el.dataset.zone], m = ARCHI.modules.find((k) => k.id === z.module);
  const F = $('#archi-fiche');
  F.innerHTML = `<h3>${esc(m.id)} · ${esc(m.nom)}</h3><p><span class="at-badge at-badge--${m.etat === 'existe' ? 'fiable' : m.etat === 'partiel' ? 'prudence' : 'indicatif'}">${esc(m.etat)}</span></p>
    <p>${esc(m.role)}</p><p><b>Données ici</b> : ${esc(z.donnees)}</p>${m.code?.length ? `<p class="legende">${m.code.map(esc).join(' · ')}</p>` : ''}
    <p><a href="architecture.html#${m.id}">Voir dans le schéma d'architecture</a></p>`;
  F.hidden = false;
  F.style.left = `${Math.min(x, innerWidth - 360)}px`; F.style.top = `${Math.min(y, innerHeight - F.offsetHeight - 10)}px`;
}

// ------------------------------------------------------------------ exports (réels : PNG de la carte avec légende et source, CSV)
function telecharger(nom, blob) { const a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = nom; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 2000); }
function exporter(type) {
  const c = couche();
  if (type === 'csv') {
    const lignes = [['code', 'commune', c.titre, 'etat', 'unite', 'periode', 'source'].join(';'),
      ...[...COMMUNES.values()].map((p) => { const v = c.valeurs[p.code]; return [p.code, p.nom, v?.v ?? '', v?.m ?? (v ? 'valeur' : 'absente'), c.unite, c.periode, c.source].join(';'); })];
    telecharger(`${c.id}-cote-d-or.csv`, new Blob(['﻿' + lignes.join('\n')], { type: 'text/csv;charset=utf-8' }));
  } else if (type === 'png') {
    const src = carte.getCanvas(), k = devicePixelRatio || 1, W = src.width, H = src.height + 70 * k;
    const cv = Object.assign(document.createElement('canvas'), { width: W, height: H }), g = cv.getContext('2d');
    g.fillStyle = '#fff'; g.fillRect(0, 0, W, H); g.drawImage(src, 0, 0);
    g.fillStyle = jeton('--encre'); g.font = `600 ${15 * k}px "Source Sans 3 Variable", sans-serif`;
    g.fillText(`${c.titre} (${c.unite}), ${c.periode}`, 12 * k, src.height + 24 * k);
    let x = 12 * k;
    c.classes.forEach((cl) => { g.fillStyle = teinte(cl.teinte); g.fillRect(x, src.height + 34 * k, 14 * k, 10 * k); g.fillStyle = jeton('--encre-2'); g.font = `${11 * k}px sans-serif`; g.fillText(cl.libelle, x + 18 * k, src.height + 43 * k); x += (g.measureText(cl.libelle).width + 34 * k); });
    g.fillStyle = jeton('--encre-3'); g.fillText(`Source : ${c.source}. Hachures : non diffusé. Contours : IGN. Atlas, maquette.`, 12 * k, src.height + 62 * k);
    cv.toBlob((b) => telecharger(`${c.id}.png`, b));
  } else if (type === 'lien') {
    navigator.clipboard?.writeText(location.href).then(() => annoncer('Lien de la vue copié.'), () => annoncer('Copie impossible : le lien est dans la barre d\'adresse.'));
  }
}

// ------------------------------------------------------------------ dialogues : tableau de la carte, comparaison, garder
function ouvrir(html) { $('#dialogue-contenu').innerHTML = html; $('#dialogue').showModal(); }
function tableauCarte() {
  const c = couche();
  const lignes = [...COMMUNES.values()].map((p) => ({ p, v: c.valeurs[p.code] })).sort((a, b) => a.p.nom.localeCompare(b.p.nom, 'fr'));
  ouvrir(`<h2 class="serif" style="margin-top:0">${esc(c.titre)}, ${esc(c.periode)}</h2><p class="legende">La carte en tableau : les ${nombre.format(COMMUNES.size)} communes, lisibles au clavier (RGAA). Cliquer une ligne choisit la commune.</p>
    <div class="tableau-defile"><table class="at-tableau compact"><thead><tr><th>Commune</th><th>Intercommunalité</th><th>${esc(c.unite)}</th><th>Classe</th></tr></thead><tbody>
    ${lignes.map(({ p, v }) => `<tr data-choisir="${p.code}" tabindex="0"><td>${esc(p.nom)}</td><td>${esc(EPCI[p.epci]?.nom ?? '')}</td><td class="num">${esc(texteValeur(v))}</td><td>${v && 'k' in v ? esc(c.classes[v.k]?.libelle) : esc(v?.m ?? '—')}</td></tr>`).join('')}</tbody></table></div>`);
}

// ------------------------------------------------------------------ feuille du bas (téléphone) : trois hauteurs, tirée ou touchée
function initFeuille() {
  const P = $('#panneau'), H = ['basse', 'moyenne', 'haute'];
  let y0 = null, h0 = 0;
  $('#poignee').addEventListener('click', () => { P.dataset.hauteur = H[(H.indexOf(P.dataset.hauteur) + 1) % 3]; });
  $('#poignee').addEventListener('pointerdown', (e) => { y0 = e.clientY; h0 = P.offsetHeight; $('#poignee').setPointerCapture(e.pointerId); });
  $('#poignee').addEventListener('pointerup', (e) => {
    if (y0 == null) return;
    const h = h0 + (y0 - e.clientY), r = h / innerHeight;
    if (Math.abs(y0 - e.clientY) > 12) P.dataset.hauteur = r < 0.3 ? 'basse' : r < 0.68 ? 'moyenne' : 'haute';
    y0 = null;
  });
}

// ------------------------------------------------------------------ rendu d'ensemble et événements
function rendre() { rendreEntete(); rendreRail(); rendreLegende(); rendrePanneau(); rendreFrise(); rendreCarte(); rendreEchelle(); marquerArchi(); }

document.addEventListener('click', (e) => {
  const t = e.target.closest('button, [data-classe], [data-code], [data-choisir], [data-lieu]');
  if (etat.archi && !e.target.closest('#bascule-archi, #archi-fiche, .entete__ligne:first-child')) {
    const z = e.target.closest('[data-zone]');
    if (z) { e.preventDefault(); e.stopPropagation(); ficheArchi(z, e.clientX + 8, e.clientY + 8); return; }
  }
  // Téléphone : le titre de la légende la replie ou la déplie.
  if (e.target.closest('#legende .at-legende__titre')) { $('#legende').classList.toggle('ouverte'); return; }
  if (!e.target.closest('#archi-fiche')) $('#archi-fiche').hidden = true;
  if (!e.target.closest('.menu')) { $('#menu-exporter').hidden = true; $('#bouton-exporter').setAttribute('aria-expanded', 'false'); }
  if (!e.target.closest('.recherche')) $('#resultats').hidden = true;
  if (!t) return;
  const ds = t.dataset;
  if (ds.d) return agir('disposition', ds.d);
  if (ds.theme) return agir('theme', ds.theme);
  if (ds.question) return agir('question', [etat.t, ds.question]);
  if (ds.politique) { if (etat.d !== 'acteurs') etat.d = 'acteurs'; return agir('politique', ds.politique); }
  if (ds.lentille) return agir('disposition', etat.d === 'acteurs' ? 'explorer' : 'acteurs');
  if (ds.entrer) { agir('entrer', ds.entrer); return annoncer(`Lieu principal : ${nomDe(ds.entrer.slice(2))}.`); }
  if (ds.lieu) return agir('lieu', ds.lieu);
  if (ds.comparer) return agir('comparer', ds.comparer);
  if (ds.classe && !t.closest('#dialogue')) return agir('classe', Number(ds.classe));
  if (ds.tri) { tri = { cle: ds.tri, sens: tri.cle === ds.tri ? -tri.sens : ds.tri === 'nom' ? 1 : -1 }; return rendrePanneau(); }
  if (ds.code && t.tagName === 'TR') return agir('selection', ds.code);
  if (ds.choisir) { $('#dialogue').close(); return agir('selection', ds.choisir); }
  if (ds.institution) { agir('selection', ds.institution.replace('g:', 'e:')); return; }
  if (ds.structure) { const pol = COMP.politiques.find((p) => p.par_commune.some((v) => [v].flat().some((k) => COMP.porteurs[k]?.id === ds.structure))); if (pol) agir('politique', pol.id); return; }
  if ('effacer' in ds) return agir('effacer');
  if (ds.export) { if (t.getAttribute('aria-disabled') !== 'true') exporter(ds.export); $('#menu-exporter').hidden = true; return; }
  if (ds.trois === 'ou') { const k = valeurDe(etat.s)?.k; if (k != null) agir('classe', k); return; }
  if (ds.trois === 'pourquoi') return $('[data-zone="explication"]')?.scrollIntoView({ behavior: sansMouvement() ? 'auto' : 'smooth' });
  if (ds.trois === 'decisions') return $('#trois-reponse')?.scrollIntoView({ behavior: sansMouvement() ? 'auto' : 'smooth' });
  if (t.id === 'bascule-archi') return agir('archi');
  if (t.id === 'bouton-tableau') return tableauCarte();
  if (t.id === 'bouton-exporter') { const m = $('#menu-exporter'); m.hidden = !m.hidden; t.setAttribute('aria-expanded', !m.hidden); if (!m.hidden) m.querySelector('button').focus(); return; }
  if (t.id === 'bouton-garder') return ouvrir(`<h2 class="serif" style="margin-top:0">Garder cette vue</h2><p>Garder dans un dossier demande un compte : un dossier garde la vue <b>et la version des données</b>, pour reprendre l'analyse plus tard. L'atelier ouvre au cycle 2 (ProConnect).</p><p>Sans compte : le lien de la vue garde déjà le lieu, la question, la couche, la sélection et la comparaison.</p><button class="at-btn at-btn--principal" data-export="lien">Copier le lien de la vue</button>`);
  if (t.id === 'bouton-compare') return ouvrir(`<h2 class="serif" style="margin-top:0">${etat.s ? `Comparer ${esc(nomDe(etat.s))} à…` : 'Comparer à…'}</h2>
    <p>${esc(A.fiches[etat.s]?.groupe ?? 'Groupe des communes semblables : fiche non embarquée dans la maquette.')}</p>
    ${['semblables', 'voisines', 'epci'].map((k) => `<p><label><input type="radio" name="cmp" value="${k}" ${etat.compare === k ? 'checked' : ''}> ${{ semblables: 'Les communes semblables (par défaut ; celles de la Côte-d\'Or sont nommées)', voisines: 'Les communes voisines', epci: 'Les communes de son intercommunalité' }[k]}</label></p>`).join('')}
    <p class="legende">Maj + clic sur la carte ajoute une commune à la comparaison. La comparaison se lit en disposition « Diagnostiquer et comparer ».</p>`);
});
document.addEventListener('change', (e) => {
  if (e.target.name === 'couche') agir('couche', e.target.value);
  if (e.target.name === 'cmp') { agir('compare', e.target.value); }
  if (e.target.id === 'calque-epci' || e.target.id === 'calque-lieux') rendreCarte();
  if (e.target.id === 'disposition-mobile') agir('disposition', e.target.value);
  if (e.target.id === 'question-mobile') agir('question', e.target.value.split('|'));
});
document.addEventListener('input', (e) => {
  if (e.target.id === 'champ-recherche') chercher(e.target.value);
  if (e.target.id === 'frise-a' || e.target.id === 'frise-b') {
    const an = A.serie_population.annees;
    let a = Number($('#frise-a').value), b = Number($('#frise-b').value);
    if (a > b) [a, b] = [b, a];
    etat.an = [an[a], an[b]]; rendrePanneau();
  }
});
document.addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); $('#champ-recherche').focus(); return; }
  if (e.target.id === 'champ-recherche') {
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); actif = (actif + (e.key === 'ArrowDown' ? 1 : -1) + resultats.length) % Math.max(resultats.length, 1); $$('#resultats [role=option]').forEach((o, i) => o.setAttribute('aria-selected', i === actif)); $('#champ-recherche').setAttribute('aria-activedescendant', `r${actif}`); }
    if (e.key === 'Enter') { e.preventDefault(); choisir(actif); }
    if (e.key === 'Escape') { $('#resultats').hidden = true; }
    return;
  }
  if (e.key === 'Escape' && !$('#dialogue').open) { agir('effacer'); return; }
  if (e.target.closest('#carte')) return clavierCarte(e);
  if ((e.key === 'Enter' || e.key === ' ') && e.target.dataset.classe) { e.preventDefault(); agir('classe', Number(e.target.dataset.classe)); }
  if ((e.key === 'Enter') && e.target.dataset.choisir) { $('#dialogue').close(); agir('selection', e.target.dataset.choisir); }
  // Onglets des dispositions : flèches gauche et droite (motif ARIA des onglets).
  if (e.target.closest('#dispositions') && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) {
    const ks = Object.keys(DISPOSITIONS), i = (ks.indexOf(etat.d) + (e.key === 'ArrowRight' ? 1 : -1) + ks.length) % ks.length;
    agir('disposition', ks[i]); $(`#dispositions [data-d="${ks[i]}"]`).focus();
  }
});
$('#resultats').addEventListener('mousedown', (e) => { const o = e.target.closest('[data-i]'); if (o) { e.preventDefault(); choisir(Number(o.dataset.i)); } });

lireAdresse();
initCarte();
initFeuille();
rendre();
