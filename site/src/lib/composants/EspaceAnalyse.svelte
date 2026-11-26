<script>
	// « Lire le territoire » (demande de T du 17 novembre) : cartographier les données et les indicateurs aux échelles
	// des collectivités, en rassembler le plus possible et dire l'origine de chacun (statistique publique, registre
	// administratif, déclaration…). Un mode de carte par dimension ; un aplat et des cercles superposés ; communes et
	// intercommunalités, la valeur du département en repère ; un panneau pour le territoire choisi ; des définitions qui
	// s'ouvrent les unes dans les autres ; des territoires épinglés, comparés côte à côte.
	// Tout l'état tient dans l'adresse (partageable) : rien n'est mémorisé chez le visiteur (RG31).
	// Aucun classement (RG20) : les listes restent alphabétiques, la position se lit dans la distribution.
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import '../styles/analyser.css';
	import { lienApercu, lienComparer, lienIndicateur, lienTerritoire } from '../liens.js';
	import { COURTS } from '../provenance.js';
	import { dateLongue, evolutionEnPourcent, formaterNombre, normaliser } from '../texte.js';
	import Provenance from './Provenance.svelte';

	let { analyse, definitions, glossaire, departement, miseAJour, dimensions, familles = {} } = $props();
	const RAYON = 80;
	const MAX_EPINGLES = 4;
	const premiere = () => analyse.dimensions[0];

	let fond = $state(null);
	let couches = $state({}); // slug → couche chargée
	let dimId = $state(premiere().id);
	let aplat = $state(premiere().aplats[0]?.slug ?? '');
	let symbole = $state('');
	let echelle = $state('communes'); // « communes » ou « epci »
	let choisie = $state(null);
	let survol = $state(null);
	let epingles = $state([]);
	let limites = $state(true);
	let bulle = $state({ x: 0, y: 0 });
	let cadre = $state(null);
	let ouverte = $state(null); // définition ouverte (identifiant)
	let terme = $state(null); // terme du glossaire ouvert dans une définition
	let recherche = $state('');
	let conteneur = $state();
	let pret = $state(false); // l'adresse est lue : on peut charger les couches de la bonne dimension
	let series = $state({}); // id → série chargée (axe du temps)
	let annee = $state(null); // année de fin de la frise ; l'année de départ est la première de la série
	let defile = $state(false);

	// Origine de chaque couche : les familles de `contenus/provenances.yaml`, dans cet ordre ; un filtre les isole.
	const ORDRE_ORIGINES = ['statistique', 'administratif', 'declaratif', 'local', 'contribution'];
	let origine = $state('');
	const deLOrigine = (c) => !origine || (ORDRE_ORIGINES.includes(c.famille) ? c.famille : 'autre') === origine;
	function parOrigine(liste) {
		const groupes = ORDRE_ORIGINES.map((f) => ({ f, couches: liste.filter((c) => c.famille === f) }));
		groupes.push({ f: 'autre', couches: liste.filter((c) => !ORDRE_ORIGINES.includes(c.famille)) });
		return groupes.filter((g) => g.couches.length);
	}
	const nomOrigine = (f) => familles[f]?.libelle ?? 'Origine non classée';
	// Répartitions des vues détaillées (âges, statut d'occupation…) : une couche par ligne, regroupées par vue et
	// chargées seulement quand on en choisit une, pour garder l'espace léger.
	const deRepartition = (d) => (d.repartitions ?? []).flatMap((r) => r.couches);
	const toutes = $derived(analyse.dimensions.flatMap((d) => [...d.aplats, ...d.symboles, ...deRepartition(d)]));
	const origines = $derived(parOrigine(toutes).map((g) => ({ f: g.f, n: g.couches.length })));

	const dim = $derived(analyse.dimensions.find((d) => d.id === dimId));
	const aplats = $derived(dim.aplats.filter(deLOrigine));
	const symboles = $derived(dim.symboles.filter(deLOrigine));
	const repartitions = $derived(
		(dim.repartitions ?? []).map((r) => ({ ...r, couches: r.couches.filter(deLOrigine) })).filter((r) => r.couches.length)
	);
	const repartitionChoisie = $derived(deRepartition(dim).find((c) => c.slug === aplat) ?? null);
	const indicateurs = $derived([...aplats, ...(repartitionChoisie ? [repartitionChoisie] : []), ...symboles]);
	const enEpci = $derived(echelle === 'epci');
	const parCode = $derived(new Map((fond?.communes ?? []).map((c) => [c.c, { ...c, type: 'commune' }])));
	// Une intercommunalité : ses communes du département, et le centre de leurs centres pour placer son cercle.
	const epcis = $derived.by(() => {
		const m = new Map();
		for (const e of fond?.intercommunalites ?? []) {
			const membres = (fond?.communes ?? []).filter((c) => c.e === e.c);
			if (!membres.length) continue;
			const x = membres.reduce((s, c) => s + c.x, 0) / membres.length;
			const y = membres.reduce((s, c) => s + c.y, 0) / membres.length;
			m.set(e.c, { ...e, type: 'epci', membres, x, y });
		}
		return m;
	});
	const trouver = (code) => parCode.get(code) ?? epcis.get(code) ?? null;
	const parNom = $derived(new Map((fond?.communes ?? []).map((c) => [normaliser(c.n), c.c])));
	const alphabetique = $derived(fond ? [...fond.communes].sort((a, b) => a.n.localeCompare(b.n, 'fr')) : []);
	// Un aplat « t:<série> » est une carte dans le temps : taux d'évolution annuel moyen depuis la première année.
	const serieAplat = $derived(aplat.startsWith('t:') ? (series[aplat.slice(2)] ?? null) : null);
	const coucheAplat = $derived(aplat && !aplat.startsWith('t:') ? couches[aplat] : null);
	const coucheSymbole = $derived(symbole ? couches[symbole] : null);
	const vue = $derived(cadre ? `${cadre.x} ${cadre.y} ${cadre.l} ${cadre.h}` : `0 0 ${dimensions.largeur} ${dimensions.hauteur}`);
	const zoom = $derived(cadre ? dimensions.largeur / cadre.l : 1);

	// Partie d'une couche à l'échelle d'un territoire : la couche elle-même, ou son volet intercommunal.
	const partie = (c, type) => (!c ? null : type === 'epci' ? (c.epci ?? null) : c);
	const valeur = (c, t) => (t ? partie(c, t.type)?.valeurs[t.c] : undefined);
	const territoires = $derived(enEpci ? [...epcis.values()] : [...parCode.values()]);
	const contours = (t) => (t.type === 'epci' ? t.membres.map((m) => m.d) : [t.d]);

	const cercles = $derived.by(() => {
		const p = partie(coucheSymbole, enEpci ? 'epci' : 'commune');
		if (!p || !fond) return [];
		return territoires
			.filter((t) => p.valeurs[t.c]?.v > 0)
			.map((t) => ({ c: t.c, x: t.x, y: t.y, r: RAYON * Math.sqrt(p.valeurs[t.c].v / (p.maximum || 1)) }))
			.sort((a, b) => b.r - a.r);
	});
	const epinglees = $derived(
		epingles
			.map(trouver)
			.filter(Boolean)
			.sort((a, b) => a.n.localeCompare(b.n, 'fr'))
	);

	// Distribution départementale d'une couche, à chaque échelle : repère de position, jamais un rang.
	function stats(valeurs) {
		const v = Object.values(valeurs ?? {})
			.map((x) => x.v)
			.filter((x) => typeof x === 'number')
			.sort((a, b) => a - b);
		const q = (p) => v[Math.min(v.length - 1, Math.max(0, Math.round(p * (v.length - 1))))];
		return v.length ? { min: v[0], q1: q(0.25), mediane: q(0.5), q3: q(0.75), max: v[v.length - 1], n: v.length } : null;
	}
	const distributions = $derived(
		Object.fromEntries(Object.entries(couches).map(([slug, c]) => [slug, { commune: stats(c.valeurs), epci: stats(c.epci?.valeurs) }]))
	);

	// Chaque couche n'est demandée qu'une fois : l'ensemble des demandes n'est pas réactif, pour que l'arrivée d'une
	// couche ne relance pas l'effet sur celles encore en chemin.
	const demandees = new Set();
	async function charger(slug) {
		if (!slug || demandees.has(slug)) return;
		demandees.add(slug);
		const r = await fetch(resolve('/cartes/couches/[slug].json', { slug }));
		if (r.ok) {
			const c = await r.json();
			couches = { ...couches, [slug]: c };
		} else demandees.delete(slug);
	}
	$effect(() => {
		if (pret) for (const i of indicateurs) charger(i.slug);
	});
	const demandeesSeries = new Set();
	async function chargerSerie(id) {
		if (!id || demandeesSeries.has(id)) return;
		demandeesSeries.add(id);
		const r = await fetch(resolve('/series/[id].json', { id }));
		if (r.ok) {
			const s = await r.json();
			series = { ...series, [id]: s };
		} else demandeesSeries.delete(id);
	}
	$effect(() => {
		if (pret) for (const s of dim.series ?? []) chargerSerie(s.id);
	});

	// Axe du temps. Classes fixes, symétriques autour de zéro, les mêmes que l'évolution de la population :
	// une baisse et une hausse se lisent de la même façon, d'une année à l'autre de la frise.
	const SEUILS_TEMPS = [-1, -0.25, 0.25, 1];
	const TEINTES_TEMPS = ['--donnees-div-moins-2', '--donnees-div-moins-1', '--donnees-div-0', '--donnees-div-plus-1', '--donnees-div-plus-2'];
	const LIBELLES_TEMPS = ['Baisse de plus de 1 % par an', 'Baisse de 0,25 à 1 % par an', 'Stable, à 0,25 % près', 'Hausse de 0,25 à 1 % par an', 'Hausse de plus de 1 % par an'];
	const anneesSerie = $derived(serieAplat?.annees ?? []);
	const anneeFin = $derived(annee && anneesSerie.includes(annee) ? annee : anneesSerie[anneesSerie.length - 1]);
	function taux(s, code, fin) {
		const v = s?.valeurs[code];
		if (!v) return null;
		const i0 = v.findIndex((x) => typeof x === 'number' && x > 0);
		const i1 = s.annees.indexOf(fin);
		if (i0 < 0 || i1 <= i0 || typeof v[i1] !== 'number') return null;
		const duree = s.annees[i1] - s.annees[i0];
		return { taux: (Math.pow(v[i1] / v[i0], 1 / duree) - 1) * 100, depuis: s.annees[i0] };
	}
	const classeTemps = (t) => SEUILS_TEMPS.filter((s) => t >= s).length;
	function defiler() {
		if (defile) return void (defile = false);
		defile = true;
		const pas = () => {
			if (!defile) return;
			const i = anneesSerie.indexOf(anneeFin);
			if (i >= anneesSerie.length - 1) return void (defile = false);
			annee = anneesSerie[i + 1];
			ecrireAdresse();
			setTimeout(pas, 900);
		};
		annee = anneesSerie[1] ?? anneeFin;
		setTimeout(pas, 900);
	}
	// Mini-courbe d'une série pour un territoire : une valeur absente coupe le trait, jamais interpolée.
	function trace(s, code) {
		const v = s?.valeurs[code];
		if (!v) return null;
		const nums = v.filter((x) => typeof x === 'number');
		if (nums.length < 2) return null;
		const min = Math.min(...nums);
		const max = Math.max(...nums);
		const a0 = s.annees[0];
		const a1 = s.annees[s.annees.length - 1];
		const x = (a) => ((a - a0) / (a1 - a0 || 1)) * 116 + 2;
		const y = (n) => 26 - ((n - min) / (max - min || 1)) * 22;
		let d = '';
		let leve = true;
		v.forEach((n, i) => {
			if (typeof n !== 'number') return void (leve = true);
			d += `${leve ? 'M' : 'L'}${x(s.annees[i]).toFixed(1)} ${y(n).toFixed(1)}`;
			leve = false;
		});
		const i0 = v.findIndex((n) => typeof n === 'number');
		const i1 = v.findLastIndex((n) => typeof n === 'number');
		// Une série qui passe par zéro montre sa ligne de zéro : au-dessus ou au-dessous se lit sans les nombres.
		const zero = min < 0 && max > 0 ? y(0) : null;
		return { d, zero, debut: [s.annees[i0], v[i0]], fin: [s.annees[i1], v[i1]], variation: evolutionEnPourcent(s, v[i0], v[i1]) };
	}

	// Médiane écrite avec la précision des valeurs de la couche (« 27 110 », « 14,0 »).
	function mediane(slug, type) {
		const d = distributions[slug]?.[type];
		if (!d) return '—';
		const exemple = Object.values(couches[slug].valeurs).find((x) => x.t)?.t ?? '';
		const decimales = (exemple.split(',')[1] ?? '').replace(/\D/g, '').length;
		return formaterNombre(d.mediane, decimales);
	}

	function ecrireAdresse() {
		const u = new URL(location.href);
		const p = { d: dimId, a: aplat, s: symbole, y: aplat.startsWith('t:') && annee ? String(annee) : '', n: enEpci ? 'epci' : '', o: origine, c: choisie?.c ?? '', e: epingles.join(',') };
		for (const [k, v] of Object.entries(p)) v ? u.searchParams.set(k, v) : u.searchParams.delete(k);
		history.replaceState(history.state, '', u);
	}
	function changerOrigine(f) {
		origine = f;
		// La couche montrée reste si elle est de cette origine ; sinon la première qui l'est, ou aucune.
		const vus = [...dim.aplats, ...deRepartition(dim)].filter(deLOrigine);
		if (aplat && !aplat.startsWith('t:') && !vus.some((c) => c.slug === aplat)) aplat = vus[0]?.slug ?? '';
		if (aplat.startsWith('t:') && f && f !== 'statistique') aplat = vus[0]?.slug ?? '';
		if (symbole && !dim.symboles.filter(deLOrigine).some((c) => c.slug === symbole)) symbole = '';
		ecrireAdresse();
	}
	function changerDimension(id) {
		dimId = id;
		const d = analyse.dimensions.find((x) => x.id === id);
		const vus = d.aplats.filter(deLOrigine);
		aplat = vus[0]?.slug ?? '';
		symbole = vus.length ? '' : (d.symboles.filter(deLOrigine)[0]?.slug ?? '');
		ouverte = null;
		annee = null;
		defile = false;
		ecrireAdresse();
	}
	function changerEchelle(e) {
		echelle = e;
		// Le territoire choisi suit l'échelle : une commune mène à son intercommunalité, et inversement rien n'est perdu.
		if (choisie?.type === 'commune' && e === 'epci') choisie = epcis.get(choisie.e) ?? null;
		else if (choisie?.type === 'epci' && e === 'communes') choisie = null;
		ecrireAdresse();
	}

	onMount(async () => {
		const q = new URLSearchParams(location.search);
		if (analyse.dimensions.some((d) => d.id === q.get('d'))) {
			dimId = q.get('d');
			const d = analyse.dimensions.find((x) => x.id === dimId);
			const valides = [
				...d.aplats.map((x) => x.slug),
				...deRepartition(d).map((x) => x.slug),
				...(d.series ?? []).filter((x) => x.carte).map((x) => `t:${x.id}`)
			];
			aplat = valides.includes(q.get('a')) ? q.get('a') : (d.aplats[0]?.slug ?? '');
			if (Number(q.get('y'))) annee = Number(q.get('y'));
			symbole = d.symboles.some((x) => x.slug === q.get('s')) ? q.get('s') : d.aplats.length ? '' : (d.symboles[0]?.slug ?? '');
		}
		if (q.get('n') === 'epci') echelle = 'epci';
		if (origines.some((g) => g.f === q.get('o'))) changerOrigine(q.get('o'));
		pret = true;
		const r = await fetch(resolve('/cartes/fond.json'));
		fond = await r.json();
		epingles = (q.get('e') ?? '').split(',').filter((c) => trouver(c)).slice(0, MAX_EPINGLES);
		if (q.get('c') && trouver(q.get('c'))) choisir(trouver(q.get('c')));
	});

	function clavier(ev) {
		const cible = ev.target;
		if (['INPUT', 'SELECT', 'TEXTAREA'].includes(cible?.tagName) || ev.ctrlKey || ev.metaKey || ev.altKey) return;
		const n = Number(ev.key);
		if (n >= 1 && n <= analyse.dimensions.length) changerDimension(analyse.dimensions[n - 1].id);
		if (ev.key === 'Escape') {
			if (terme) terme = null;
			else if (ouverte) ouverte = null;
		}
	}

	const aLEchelle = (commune) => (enEpci ? (epcis.get(commune.e) ?? null) : commune);
	function remplissage(code) {
		if (serieAplat) {
			const t = aLEchelle(parCode.get(code));
			const r = t ? taux(serieAplat, t.c, anneeFin) : null;
			return r ? `var(${TEINTES_TEMPS[classeTemps(r.taux)]})` : 'url(#a-hachure-absent)';
		}
		const p = partie(coucheAplat, enEpci ? 'epci' : 'commune');
		if (!p) return 'var(--carte-fond)';
		const t = aLEchelle(parCode.get(code));
		const v = t ? p.valeurs[t.c] : undefined;
		if (v && 'k' in v) return `var(${p.classes[v.k].teinte})`;
		return v?.m === 'Secret statistique' ? 'url(#a-hachure-secret)' : 'url(#a-hachure-absent)';
	}
	const texteDe = (c, t) => {
		if (!c) return '…';
		if (t?.type === 'epci' && !c.epci) return 'pas de valeur à cette échelle';
		const v = valeur(c, t);
		if (!v) return 'non disponible';
		return v.t !== undefined ? `${v.t} ${c.unite}` : v.m.toLowerCase();
	};
	function position(slug, t) {
		const d = distributions[slug]?.[t.type];
		const v = valeur(couches[slug], t)?.v;
		if (!d || typeof v !== 'number' || d.max === d.min) return null;
		const p = (x) => ((x - d.min) / (d.max - d.min)) * 100;
		const cote = v > d.q3 ? 'au-dessus de la moitié centrale' : v < d.q1 ? 'au-dessous de la moitié centrale' : 'dans la moitié centrale';
		const qui = t.type === 'epci' ? 'des intercommunalités' : 'des communes';
		// Repère du département, quand il tombe dans l'étendue des valeurs.
		const dep = couches[slug]?.departement?.v;
		const repere = typeof dep === 'number' && dep >= d.min && dep <= d.max ? p(dep) : null;
		return { v: p(v), q1: p(d.q1), q3: p(d.q3), med: p(d.mediane), dep: repere, texte: `${cote} ${qui} du département` };
	}

	function borner(l, x, y) {
		const h = (l * dimensions.hauteur) / dimensions.largeur;
		return { l, h, x: Math.max(0, Math.min(x, dimensions.largeur - l)), y: Math.max(0, Math.min(y, dimensions.hauteur - h)) };
	}
	function zoomer(f, cx, cy) {
		const l0 = cadre?.l ?? dimensions.largeur;
		const l = Math.min(dimensions.largeur, Math.max(160, l0 / f));
		if (l >= dimensions.largeur) return void (cadre = null);
		const h0 = (l0 * dimensions.hauteur) / dimensions.largeur;
		const x = cx ?? (cadre?.x ?? 0) + l0 / 2;
		const y = cy ?? (cadre?.y ?? 0) + h0 / 2;
		cadre = borner(l, x - l / 2, y - (l * dimensions.hauteur) / dimensions.largeur / 2);
	}
	function choisir(t) {
		choisie = t;
		if (!cadre && t.type === 'commune') cadre = borner(1100, t.x - 550, t.y - (550 * dimensions.hauteur) / dimensions.largeur);
		ecrireAdresse();
	}
	function basculerEpingle(code) {
		epingles = epingles.includes(code) ? epingles.filter((x) => x !== code) : [...epingles, code].slice(-MAX_EPINGLES);
		ecrireAdresse();
	}
	function allerA(ev) {
		const code = parNom.get(normaliser(ev.currentTarget.value));
		if (code) {
			const c = parCode.get(code);
			choisir(aLEchelle(c) ?? c);
			zoomer(1, c.x, c.y);
			recherche = '';
		}
	}

	let glisse = null;
	let deplace = false;
	function presser(ev) {
		deplace = false;
		if (cadre) glisse = { px: ev.clientX, py: ev.clientY, x: cadre.x, y: cadre.y };
	}
	function bouger(ev) {
		const code = ev.target.dataset?.c;
		const t = code ? trouver(code) : null;
		survol = t ? (t.type === 'commune' ? aLEchelle(t) : t) : null;
		const r = conteneur.getBoundingClientRect();
		bulle = { x: Math.min(ev.clientX - r.left + 14, r.width - 250), y: Math.max(ev.clientY - r.top - 14, 4) };
		if (glisse) {
			const u = cadre.l / r.width;
			const dx = (glisse.px - ev.clientX) * u;
			const dy = (glisse.py - ev.clientY) * u;
			if (Math.abs(dx) + Math.abs(dy) > 3 * u) deplace = true;
			cadre = borner(cadre.l, glisse.x + dx, glisse.y + dy);
		}
	}
	function relacher(ev) {
		glisse = null;
		if (deplace) return;
		const code = ev.target.dataset?.c;
		const t = code ? trouver(code) : null;
		if (t) choisir(t.type === 'commune' ? (aLEchelle(t) ?? t) : t);
	}

	// Définitions imbriquées : un terme du glossaire cité dans une définition s'ouvre à son tour.
	const termes = $derived([...glossaire].sort((a, b) => b.terme.length - a.terme.length));
	// Sans accents ni majuscules, à longueur égale : les positions trouvées valent dans le texte d'origine.
	const plat = (x) => x.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
	function morceaux(texte) {
		if (!texte) return [];
		const bas = plat(texte);
		for (const t of termes) {
			const cle = plat(t.terme.split(' (')[0]);
			const i = bas.indexOf(cle);
			if (cle.length > 3 && i >= 0) {
				return [
					{ texte: texte.slice(0, i) },
					{ texte: texte.slice(i, i + cle.length), terme: t },
					...morceaux(texte.slice(i + cle.length))
				];
			}
		}
		return [{ texte }];
	}
	const legende = $derived(partie(coucheAplat, enEpci ? 'epci' : 'commune'));
	const nombre = (n) => (typeof n === 'number' ? formaterNombre(n, Math.abs(n) < 100 && !Number.isInteger(n) ? 1 : 0) : '—');
	const signe = (n) => `${n > 0 ? '+' : n < 0 ? '−' : ''}${formaterNombre(Math.abs(n), 1)}`;
	const texteTemps = (t) => {
		const r = t && serieAplat ? taux(serieAplat, t.c, anneeFin) : null;
		return r ? `${signe(r.taux)} % par an de ${r.depuis} à ${anneeFin}` : 'non disponible';
	};
</script>

<svelte:window onkeydown={clavier} />

<header class="page-tete page-tete--seule analyse-tete">
	<div>
		<p class="surtitre">Lire le territoire · {departement.nom}</p>
		<h1 class="serif">{dim.nom}</h1>
		<p class="chapo">{dim.question}</p>
	</div>
	<label class="filtre">
		<span>Commune</span>
		<input list="communes-analyse" placeholder="Aller à une commune" bind:value={recherche} onchange={allerA} />
		<datalist id="communes-analyse">{#each alphabetique as c (c.c)}<option value={c.n}></option>{/each}</datalist>
	</label>
</header>

<nav class="modes" aria-label="Dimensions d'analyse (touches 1 à {analyse.dimensions.length})">
	{#each analyse.dimensions as d, i (d.id)}
		<button type="button" class="mode" aria-pressed={d.id === dimId} onclick={() => changerDimension(d.id)}>
			<kbd aria-hidden="true">{i + 1}</kbd>{d.nom}
		</button>
	{/each}
</nav>

<div class="origines" role="group" aria-label="Origine des données">
	<span class="legende">{toutes.length} couches, selon leur origine :</span>
	<button type="button" class="origine" aria-pressed={!origine} onclick={() => changerOrigine('')}>Toutes</button>
	{#each origines as g (g.f)}
		<button type="button" class="origine" aria-pressed={origine === g.f} title={familles[g.f]?.explication} onclick={() => changerOrigine(origine === g.f ? '' : g.f)}>
			{familles[g.f]?.libelle ?? 'Non classée'} <span class="num">{g.n}</span>
		</button>
	{/each}
</div>

<div class="couches">
	<div class="at-vues echelle-analyse" role="group" aria-label="Échelle">
		<button type="button" aria-pressed={!enEpci} onclick={() => changerEchelle('communes')}>Communes</button>
		<button type="button" aria-pressed={enEpci} onclick={() => changerEchelle('epci')}>Intercommunalités</button>
	</div>
	<label class="filtre">
		<span>Aplat</span>
		<select bind:value={aplat} onchange={ecrireAdresse}>
			<option value="">Aucun</option>
			{#each parOrigine(aplats) as g (g.f)}
				<optgroup label={nomOrigine(g.f)}>
					{#each g.couches as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
				</optgroup>
			{/each}
			{#each repartitions as r (r.titre)}
				<optgroup label="{r.titre} (répartition)">
					{#each r.couches as c (c.slug)}<option value={c.slug}>{c.ligne}</option>{/each}
				</optgroup>
			{/each}
			{#if (dim.series ?? []).some((s) => s.carte) && (!origine || origine === 'statistique')}
				<optgroup label="Dans le temps">
					{#each dim.series.filter((s) => s.carte) as s (s.id)}<option value="t:{s.id}">{s.titre} : évolution</option>{/each}
				</optgroup>
			{/if}
		</select>
	</label>
	{#if symboles.length}
		<label class="filtre">
			<span>Cercles</span>
			<select bind:value={symbole} onchange={ecrireAdresse}>
				<option value="">Aucun</option>
				{#each symboles as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
			</select>
		</label>
	{/if}
	<label class="case"><input type="checkbox" bind:checked={limites} /> Limites des intercommunalités</label>
</div>

{#if serieAplat && anneesSerie.length > 1}
	<div class="frise" role="group" aria-label="Frise du temps">
		<button type="button" class="at-btn at-btn--secondaire" onclick={defiler} aria-pressed={defile}>{defile ? 'Arrêter' : 'Faire défiler'}</button>
		<label class="frise__curseur">
			<span>Jusqu'en <b class="num">{anneeFin}</b>, depuis {anneesSerie[0]}</span>
			<input type="range" min="1" max={anneesSerie.length - 1} step="1" value={anneesSerie.indexOf(anneeFin)}
				aria-valuetext={String(anneeFin)}
				oninput={(ev) => { annee = anneesSerie[Number(ev.currentTarget.value)]; defile = false; ecrireAdresse(); }} />
		</label>
		<ol class="frise__annees" aria-hidden="true">{#each anneesSerie as a (a)}<li class:courante={a === anneeFin}>{a}</li>{/each}</ol>
	</div>
{/if}

<div class="analyse-corps">
	<div class="at-carte carte-vue" bind:this={conteneur} style:aspect-ratio="{dimensions.largeur} / {dimensions.hauteur}">
		{#if fond}
			<!-- svelte-ignore a11y_no_noninteractive_element_interactions, a11y_click_events_have_key_events : le champ Commune et le tableau des territoires épinglés sont l'équivalent au clavier -->
			<svg viewBox={vue} role="img" aria-label="Carte des {enEpci ? 'intercommunalités' : 'communes'} : {serieAplat ? `${serieAplat.titre}, évolution jusqu'en ${anneeFin}` : (coucheAplat?.titre ?? 'sans aplat')}{coucheSymbole ? `, cercles : ${coucheSymbole.titre}` : ''}." class:deplacable={cadre}
				onpointerdown={presser} onpointermove={bouger} onpointerup={relacher}
				onpointerleave={() => { survol = null; glisse = null; }}>
				<defs>
					<pattern id="a-hachure-secret" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
						<rect width="16" height="16" fill="var(--surface-sourde)" /><line x1="0" y1="0" x2="0" y2="16" stroke="var(--donnees-secret)" stroke-width="4" />
					</pattern>
					<pattern id="a-hachure-absent" width="24" height="24" patternUnits="userSpaceOnUse">
						<rect width="24" height="24" fill="var(--donnees-sans)" /><circle cx="12" cy="12" r="3" fill="var(--donnees-secret)" />
					</pattern>
				</defs>
				<g class="communes">{#each fond.communes as c (c.c)}<path d={c.d} data-c={c.c} fill={remplissage(c.c)} />{/each}</g>
				{#if limites || enEpci}<path class="limite-epci" class:limite-epci--forte={enEpci} d={fond.epci} vector-effect="non-scaling-stroke" />{/if}
				<path class="limite-dep" d={fond.departement} vector-effect="non-scaling-stroke" />
				{#each cercles as s (s.c)}<circle class="symbole" cx={s.x} cy={s.y} r={s.r / Math.sqrt(zoom)} data-c={s.c} vector-effect="non-scaling-stroke" />{/each}
				{#each epinglees as p (p.c)}{#each contours(p) as d, k (k)}<path class="commune-epinglee" {d} vector-effect="non-scaling-stroke" />{/each}{/each}
				{#if survol && survol !== choisie}{#each contours(survol) as d, k (k)}<path class="commune-survol" {d} vector-effect="non-scaling-stroke" />{/each}{/if}
				{#if choisie}{#each contours(choisie) as d, k (k)}<path class="commune-choisie" {d} vector-effect="non-scaling-stroke" />{/each}{/if}
			</svg>
			<div class="at-outils carte-zoom at-flottant">
				<button type="button" aria-label="Agrandir" onclick={() => zoomer(1.6)}>+</button>
				<button type="button" aria-label="Réduire" onclick={() => zoomer(1 / 1.6)}>−</button>
				<button type="button" aria-label="Voir tout le département" onclick={() => (cadre = null)}>⤢</button>
			</div>
			{#if survol}
				<div class="infobulle analyse-bulle" style:left="{bulle.x}px" style:top="{bulle.y}px">
					<b>{survol.n}</b>
					{#if coucheAplat}<span><small>{coucheAplat.titre}</small><br />{texteDe(coucheAplat, survol)}</span>{/if}
					{#if serieAplat}<span><small>{serieAplat.titre}</small><br />{texteTemps(survol)}</span>{/if}
					{#if coucheSymbole}<span><small>{coucheSymbole.titre}</small><br />{texteDe(coucheSymbole, survol)}</span>{/if}
					<small class="analyse-bulle__aide">Cliquer pour tout voir</small>
				</div>
			{/if}
		{:else}
			<img src={lienApercu('situation')} alt="" width={dimensions.largeur} height={dimensions.hauteur} />
		{/if}
	</div>

	<aside class="analyse-panneau" aria-label="Territoire choisi et légende" aria-live="polite">
		{#if choisie}
			<div class="at-surface panneau-commune">
				<div class="panneau-commune__tete">
					<div>
						<p class="surtitre">{choisie.type === 'epci' ? `Intercommunalité · ${choisie.membres.length} communes` : 'Commune'}</p>
						<h2 class="serif">{choisie.n}</h2>
					</div>
					<button type="button" class="at-btn at-btn--discret" aria-pressed={epingles.includes(choisie.c)} onclick={() => basculerEpingle(choisie.c)}>
						{epingles.includes(choisie.c) ? 'Désépingler' : 'Épingler'}
					</button>
				</div>
				<ul class="panneau-mesures">
					{#each indicateurs as i (i.slug)}
						{@const pos = position(i.slug, choisie)}
						<li>
							<button type="button" class="definition-lien" aria-expanded={ouverte === i.slug} onclick={() => { ouverte = ouverte === i.slug ? null : i.slug; terme = null; }}>{i.titre}</button>
							<b class="num">{texteDe(couches[i.slug], choisie)}</b>
							{#if i.famille}<span class="panneau-origine"><Provenance famille={i.famille} {familles} /></span>{/if}
							{#if pos}
								<span class="position" title={pos.texte} aria-label={pos.texte}>
									<i class="position__centre" style:left="{pos.q1}%" style:width="{Math.max(1, pos.q3 - pos.q1)}%"></i>
									<i class="position__mediane" style:left="{pos.med}%"></i>
									{#if pos.dep !== null}<i class="position__departement" style:left="{pos.dep}%" title="{departement.nom} : {couches[i.slug].departement.t} {couches[i.slug].unite}"></i>{/if}
									<i class="position__valeur" style:left="{pos.v}%"></i>
								</span>
								<small class="legende">{pos.texte}{i.periode ? ` · ${i.periode.replace('-', ' à ')}` : ''}</small>
							{/if}
							{#if ouverte === i.slug}
								<div class="definition" role="note">
									<p>
										{#each morceaux(definitions[i.fiche] ?? couches[i.slug]?.methode?.[0] ?? '') as m, k (k)}{#if m.terme}<button type="button" class="terme" aria-expanded={terme === m.terme} onclick={() => (terme = terme === m.terme ? null : m.terme)}>{m.texte}</button>{:else}{m.texte}{/if}{/each}
									</p>
									{#if terme}
										<div class="definition definition--imbriquee" role="note">
											<b>{terme.terme}</b>
											<p>{terme.definition}</p>
										</div>
									{/if}
									{#if couches[i.slug]?.departement}<p class="legende">{departement.nom} : <span class="num">{couches[i.slug].departement.t}</span> {couches[i.slug].unite}.</p>{/if}
									<p class="legende">Source : {couches[i.slug]?.source}{#if i.famille}{' · '}{familles[i.famille]?.libelle ?? COURTS[i.famille]}{/if}{#if i.fiche}{' · '}<a href={lienIndicateur(i.fiche)}>fiche de l'indicateur</a>{:else}{' · '}couche calculée pour la carte, hors du registre des indicateurs{/if}</p>
								</div>
							{/if}
						</li>
					{/each}
				</ul>
				{#if dim.series?.length}
					<h3 class="panneau-titre">Dans le temps</h3>
					<ul class="panneau-series">
						{#each dim.series as s (s.id)}
							{@const t = trace(series[s.id], choisie.c)}
							<li>
								<span>{s.titre} <small class="legende">({s.unite})</small></span>
								{#if t}
									<svg viewBox="0 0 120 28" width="120" height="28" role="img" aria-label="{s.titre} : {nombre(t.debut[1])} en {t.debut[0]}, {nombre(t.fin[1])} en {t.fin[0]}">{#if t.zero !== null}<line x1="0" x2="120" y1={t.zero} y2={t.zero} />{/if}<path d={t.d} /></svg>
									<small class="num">{nombre(t.debut[1])} en {t.debut[0]} → {nombre(t.fin[1])} en {t.fin[0]}{#if t.variation !== null}&nbsp;({signe(t.variation)} %){/if}</small>
								{:else}
									<small class="legende">{series[s.id] ? 'pas de série pour ce territoire' : '…'}</small>
								{/if}
							</li>
						{/each}
					</ul>
					<p class="legende">Source de chaque série dans le thème correspondant de la fiche.</p>
				{/if}
{#if dim.id === 'population' && analyse.anticiper}
					<h3 class="panneau-titre">Ce qui vient : {analyse.anticiper.departement}</h3>
					<ul class="panneau-anticiper">
						{#each analyse.anticiper.phrases as ph, k (k)}<li>{ph}</li>{/each}
					</ul>
					<p class="legende">Projections de l'INSEE, au département seulement : aucune n'est estimée pour une commune ou une intercommunalité.</p>
				{/if}
				<p class="carte-liens">
					<a href={lienTerritoire(choisie.type, choisie.s)}>Ouvrir la fiche de {choisie.n}</a>
					{#if choisie.type === 'commune' && epcis.get(choisie.e)}<button type="button" class="at-btn at-btn--discret" onclick={() => changerEchelle('epci')}>Voir son intercommunalité</button>{/if}
				</p>
			</div>
		{:else}
			<div class="at-surface panneau-dimension">
				<p class="surtitre">Pour qui, pour quoi</p>
				<p><b>Métiers :</b> {dim.metiers.join(', ')}.</p>
				<p><b>Documents :</b> {dim.usages.join(', ')}.</p>
				<p><b>Origine des couches :</b> {parOrigine([...dim.aplats, ...dim.symboles, ...deRepartition(dim)]).map((g) => `${g.couches.length} ${(familles[g.f]?.libelle ?? 'non classée').toLowerCase()}`).join(', ')}.</p>
				<p class="legende">Survolez un territoire pour lire ses valeurs ; cliquez pour ouvrir son panneau, l'épingler et comparer.</p>
				{#if dim.id === 'population' && analyse.anticiper}
				<h3 class="panneau-titre">Ce qui vient : {analyse.anticiper.departement}</h3>
				<ul class="panneau-anticiper">
					{#each analyse.anticiper.phrases as ph, k (k)}<li>{ph}</li>{/each}
				</ul>
				<p class="legende">Projections de l'INSEE, au département seulement : aucune n'est estimée pour une commune ou une intercommunalité.</p>
				{/if}
			</div>
		{/if}
		{#if serieAplat}
			<div class="at-legende">
				<p class="at-legende__titre">{serieAplat.titre} : taux d'évolution annuel moyen</p>
				{#each LIBELLES_TEMPS as l, k (l)}
					<div class="at-legende__ligne"><span class="at-legende__case" style:background="var({TEINTES_TEMPS[k]})"></span><span>{l}</span></div>
				{/each}
				<div class="at-legende__ligne"><span class="at-legende__case case-absent"></span><span>Non disponible</span></div>
				<p class="legende">De la première année connue à {anneeFin}, à géographie constante. Source : {serieAplat.source}.</p>
			</div>
		{/if}
		{#if coucheAplat}
			<div class="at-legende">
				<p class="at-legende__titre">{coucheAplat.titre} <small>({coucheAplat.unite})</small></p>
				<p class="legende"><Provenance famille={coucheAplat.famille} {familles} /> {coucheAplat.source}{coucheAplat.periode ? `, ${coucheAplat.periode.replace('-', ' à ')}` : ''}</p>
				{#if coucheAplat.departement}<p class="legende legende-departement">{departement.nom} : <b class="num">{coucheAplat.departement.t}</b> {coucheAplat.unite}</p>{/if}
				{#if legende}
					{#each legende.classes as c (c.libelle)}
						<div class="at-legende__ligne"><span class="at-legende__case" style:background="var({c.teinte})"></span><span class="num">{c.libelle}</span><span class="at-legende__compte">{c.n}</span></div>
					{/each}
					{#each legende.etats as e (e.mot)}
						<div class="at-legende__ligne"><span class="at-legende__case" class:case-secret={e.mot === 'Secret statistique'} class:case-absent={e.mot !== 'Secret statistique'}></span><span>{e.mot}</span><span class="at-legende__compte">{e.n}</span></div>
					{/each}
					{#if enEpci}<p class="legende">Classes établies sur les intercommunalités du département ; valeurs recalculées depuis les communes.</p>{/if}
				{:else}
					<p class="legende">Pas de valeur intercommunale pour cet indicateur : il ne s'additionne pas d'une commune à l'autre.</p>
				{/if}
			</div>
		{/if}
		{#if coucheSymbole}<p class="legende">Cercles : {coucheSymbole.titre}, surface proportionnelle à la valeur.</p>{/if}
	</aside>
</div>

{#if epinglees.length}
	<section class="bloc" aria-labelledby="titre-epingles">
		<h2 id="titre-epingles">Territoires épinglés</h2>
		<p class="legende">Par ordre alphabétique ; {MAX_EPINGLES} au plus. L'adresse de cette page garde votre sélection : copiez-la pour la partager.
			<a href={lienComparer(epinglees.map((p) => p.c))}>Comparer ces territoires sur tous les indicateurs</a></p>
		<div class="defile">
			<table class="at-tableau">
				<caption class="sr-only">{dim.nom} : territoires épinglés</caption>
				<thead>
					<tr>
						<th scope="col">Indicateur</th>
						{#each epinglees as p (p.c)}<th scope="col" class="n">{p.n} <button type="button" class="retirer" aria-label="Retirer {p.n}" onclick={() => basculerEpingle(p.c)}>×</button></th>{/each}
						<th scope="col" class="n">{departement.nom}</th>
						<th scope="col" class="n">Médiane des communes du département</th>
					</tr>
				</thead>
				<tbody>
					{#each indicateurs as i (i.slug)}
						<tr>
							<th scope="row">{i.titre}</th>
							{#each epinglees as p (p.c)}<td class="n num">{texteDe(couches[i.slug], p)}</td>{/each}
							<td class="n num">{couches[i.slug]?.departement ? `${couches[i.slug].departement.t} ${couches[i.slug].unite}` : '—'}</td>
							<td class="n num">{mediane(i.slug, 'commune')}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	</section>
{/if}

<section class="bloc axes" aria-labelledby="titre-axes">
	<h2 id="titre-axes" class="sr-only">Les trois axes de lecture</h2>
	<ul>
		{#each analyse.axes as a (a.id)}<li><b>{a.nom}.</b> {a.texte}</li>{/each}
	</ul>
</section>

<p class="legende attribution">
	Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL. Données du {dateLongue(miseAJour)} ; source de chaque
	couche dans sa définition. Aucun classement : la position d'un territoire se lit dans la distribution du département.
	<a href={resolve('/cartes') + '/'}>Toutes les cartes, une par indicateur</a>.
</p>
