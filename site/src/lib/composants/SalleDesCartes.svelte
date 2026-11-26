<script module>
	// Ce qui survit d'une page de territoire à l'autre : fond, couches, lieux déjà chargés, et le dernier cadre de la
	// caméra, pour glisser d'une commune à son intercommunalité au lieu de recharger une carte. Rien n'est écrit chez le
	// visiteur (RG31) : cette mémoire disparaît avec l'onglet.
	const memoire = { fond: null, couches: {}, lieux: null, photos: null, definitions: null, quartiers: {}, cadre: null, acteurs: {}, communActeurs: null, calques: null, carreaux: null, acteursCarte: null, employeurs: {}, details: {}, questions: null, plan: null, axes: null, tuiles: {}, competences: null };
	const demandes = new Map();
	function demander(cle, url) {
		if (!demandes.has(cle)) {
			demandes.set(
				cle,
				fetch(url)
					.then((r) => (r.ok ? r.json() : null))
					.catch(() => null)
					.then((x) => {
						if (x === null) demandes.delete(cle);
						return x;
					})
			);
		}
		return demandes.get(cle);
	}
</script>

<script>
	// Carte d'accueil d'un territoire (décision de T du 15 novembre) : une carte multi-échelle et multicouche, une
	// colonne de modes de lecture, un panneau. Cliquer un territoire ouvre sa page en gardant le mode et la couche ;
	// la caméra glisse d'une échelle à l'autre. Une couche à la fois : une question, une lecture.
	// Aucun classement (RG20) : la position se lit dans la distribution ; listes alphabétiques. Source et période sous
	// chaque valeur (RG37). Rien de personnel (RG31) : élus nommés par leur fonction, initiales au lieu de photos.
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { onMount, untrack } from 'svelte';
	import { boite, cadrer, entre, unir } from '../geometrie.js';
	import { ACTEURS, MAQUETTES, MARCHE, SOCLES, priorite } from '../iso.js';
	import { lienApercu, lienComparaison, lienIndicateur, lienSource, lienTerritoire } from '../liens.js';
	import { familleDe } from '../provenance.js';
	import { formaterNombre } from '../texte.js';
	import FenetreActeurs from './FenetreActeurs.svelte';
	import { clePersonne, tableauTheme } from '../acteurs-theme.js';
	import { SIGNE_CERTITUDE, phraseCertitudes, phraseGroupes, pluriel as plurielR, resume as resumeReseau } from '../reseau.js';
	import Provenance from './Provenance.svelte';
	import Ecarts from './graphiques/Ecarts.svelte';
	import BarresAnnuelles from './graphiques/BarresAnnuelles.svelte';
	import Courbe from './graphiques/Courbe.svelte';
	import Empilees from './graphiques/Empilees.svelte';
	import Repartition from './graphiques/Repartition.svelte';

	let { t, d } = $props();
	const C = $derived(d.carte);
	const ETATS = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé',
		hors_couverture: 'Hors du champ',
		pas_encore_disponible: 'Pas encore disponible',
		sans_objet: 'Sans objet'
	};

	// ---------------------------------------------------------------- état de lecture (dans l'adresse)
	let modeId = $state(untrack(() => d.carte.dimensions[0].id));
	// Une question à la fois (demande de T du 19 novembre) : chaque grand thème se lit question par question ; la question
	// décide de la couche, des lieux posés, des zones du plan, des constats et de la chaîne d'acteurs.
	let questionId = $state(untrack(() => d.carte.dimensions[0].questions?.[0]?.id ?? null));
	let coucheSlug = $state(untrack(() => d.carte.dimensions[0].questions?.[0]?.couches[0] ?? d.carte.dimensions[0].couches[0]?.slug ?? ''));
	let voirLieux = $state(true);
	let calquesOuverts = $state(false); // calques en menu, quand la colonne de gauche passe en barre
	let lieuxCarte = $state(true); // lieux dessinés : suivent la case après l'image qui suit le geste (H2)
	let voirLimites = $state(true);
	let voirQuartiers = $state(false);
	// Calques géographiques : relief, occupation du sol, habitants au carreau de 200 m ; aucun n'est montré d'office.
	let calques = $state(memoire.calques);
	let carreaux = $state(memoire.carreaux);
	let actifs = $state({});
	const ORDRE_CALQUES = ['occupation', 'carreaux', 'relief']; // le relief par-dessus : ses ombres assombrissent le reste
	const calquesVus = $derived(
		(calques ?? []).filter((k) => actifs[k.id]).sort((a, b) => ORDRE_CALQUES.indexOf(a.id) - ORDRE_CALQUES.indexOf(b.id))
	);
	const lienCalque = (href) => resolve('/cartes/calques/[nom]', { nom: href.split('/').pop() });
	function basculerCalque(k, oui) {
		actifs[k.id] = oui;
		if (oui && k.type === 'chemins' && !carreaux)
			demander('carreaux', lienCalque(k.href)).then((x) => (carreaux = memoire.carreaux = x));
	}
	let onglet = $state('essentiel');
	let volet = $state('essentiel'); // contenu montré : suit l'onglet après l'image qui suit le geste (H2)
	// Onglet « Acteurs » : par politique publique (qui est compétent, décide, met en œuvre, finance, contrôle) ou par
	// élus. Les fichiers sont demandés à la première ouverture ; un acteur peut montrer son périmètre sur la carte.
	// La question choisit la vue : la chaîne de sa politique publique, ou la gouvernance (liens et élus) pour les
	// questions qui en parlent ; le visiteur peut en changer, jusqu'à la question suivante.
	let sousVue = $state(null);
	// Fenêtre « Acteurs » (demande de T du 20 novembre) : l'onglet en est la porte d'entrée ; { vue } quand elle est ouverte.
	let fenetre = $state(null);
	const polActeurs = $derived(enCompetence ? politiqueId : (question?.politiques?.[0] ?? chaines?.politiques?.[0]?.id ?? null));
	const populationIci = $derived(Number(String(t.cartouche?.population ?? t.cartouche?.population_texte ?? '').replace(/\D/g, '')) || null);
	function ouvrirFenetre(vue = 'intervient') {
		themeFenetre = modeId;
		questionFenetre = enCompetence ? null : (question?.id ?? null);
		fenetre = { vue };
	}
	let chaines = $state(memoire.acteurs[untrack(() => t.slug)] ?? null);
	let communActeurs = $state(memoire.communActeurs);
	let perimetre = $state(null); // { id, nom, codes }
	const mode = $derived(C.dimensions.find((x) => x.id === modeId) ?? C.dimensions[0]);
	const question = $derived(mode.questions?.find((q) => q.id === questionId) ?? mode.questions?.[0] ?? null);
	const couche = $derived(mode.couches.find((x) => x.slug === coucheSlug) ?? mode.couches.find((x) => x.slug === question?.couches[0]) ?? mode.couches[0] ?? null);
	const coucheDe = (slug) => mode.couches.find((x) => x.slug === slug) ?? null;
	// ---------------------------------------------------------------- bandeau de situation (demande de T du 19 novembre au soir)
	// Une jauge par grand thème : une mesure clé (registre, proposition à valider par T), sa valeur et la bande des communes
	// semblables (moitié centrale en gris, médiane en trait fin, le territoire en trait épais). Aucun rang, aucune couleur
	// de jugement. La jauge choisit le thème ; son explication s'ouvre au survol, s'épingle d'un clic sur la jauge du thème
	// ouvert (seul geste possible au doigt), et ses termes soulignés ouvrent une seconde bulle : le groupe, la source.
	const jauges = $derived((C.jauges ?? []).filter((j) => C.dimensions.some((m) => m.id === j.dimension)));
	let salle = $state();
	let bulle = $state(null); // { j: jauge, x, epinglee }
	let sousBulle = $state(null); // 'groupe' | 'source'
	let minuteurBulle;
	// Les moyens de la fiche ancrée s'expliquent par la même bulle que les jauges.
	const moyens = $derived((C.moyens ?? []).map((m) => ({ ...m, dimension: `moyen:${m.id}`, nom: 'Ses moyens' })));
	const jaugeBulle = $derived(bulle ? [...jauges, ...moyens].find((j) => j.dimension === bulle.j) : null);
	const LARGEUR_BULLE = 340;
	function placerBulle(el) {
		const s = salle?.getBoundingClientRect();
		const r = el.getBoundingClientRect();
		if (!s) return { x: 8, y: 0 };
		// Depuis la fiche ancrée : la bulle se pose à sa gauche, pour ne pas la couvrir.
		const f = el.closest('.salle__fiche-ancree')?.getBoundingClientRect();
		if (f && f.left - s.left - LARGEUR_BULLE - 10 >= 8) return { x: f.left - s.left - LARGEUR_BULLE - 10, y: r.top - s.top - 6 };
		return { x: Math.max(8, Math.min(r.left - s.left, s.width - Math.min(LARGEUR_BULLE, s.width - 16) - 8)), y: r.bottom - s.top + 6 };
	}
	function survolerJauge(j, el, ev) {
		if (ev?.pointerType === 'touch' || !j.id) return;
		clearTimeout(minuteurBulle);
		const ouvrir = () => {
			bulle = { j: j.dimension, ...placerBulle(el), epinglee: false };
			sousBulle = null;
		};
		// Une bulle déjà ouverte passe tout de suite à la jauge voisine ; sinon un court délai évite les bulles au passage.
		if (bulle && !bulle.epinglee) ouvrir();
		else if (!bulle) minuteurBulle = setTimeout(ouvrir, ev ? 260 : 0);
		else if (bulle.j !== j.dimension) minuteurBulle = setTimeout(ouvrir, 420);
	}
	function quitterJauge() {
		clearTimeout(minuteurBulle);
		if (bulle?.epinglee) return;
		minuteurBulle = setTimeout(() => {
			bulle = null;
			sousBulle = null;
		}, 260);
	}
	function garderBulle() {
		clearTimeout(minuteurBulle);
	}
	function cliquerJauge(j, el) {
		clearTimeout(minuteurBulle);
		if (j.dimension !== modeId) {
			changerMode(j.dimension);
			if (bulle && bulle.j !== j.dimension) bulle = null;
			return;
		}
		// La jauge du thème ouvert : épingler (ou détacher) son explication.
		if (!j.id) return;
		bulle = bulle?.j === j.dimension && bulle.epinglee ? null : { j: j.dimension, ...placerBulle(el), epinglee: true };
		sousBulle = null;
	}
	function epinglerMesure(m, el) {
		clearTimeout(minuteurBulle);
		if (!m.id) return;
		bulle = bulle?.j === m.dimension && bulle.epinglee ? null : { j: m.dimension, ...placerBulle(el), epinglee: true };
		sousBulle = null;
	}
	function fermerBulle() {
		clearTimeout(minuteurBulle);
		bulle = null;
		sousBulle = null;
	}
	// Seconde bulle : à droite de la première, à la hauteur du terme ; à gauche s'il n'y a pas la place.
	const LARGEUR_SOUS_BULLE = 270;
	function ouvrirSousBulle(type, el, ev, bascule = false) {
		if (ev?.type === 'pointerenter' && ev.pointerType === 'touch') return;
		garderBulle();
		if (bascule && sousBulle?.type === type) return (sousBulle = null);
		const s = salle?.getBoundingClientRect();
		const r = el.getBoundingClientRect();
		const b = el.closest('.salle__bulle')?.getBoundingClientRect();
		if (!s || !b) return;
		const droite = b.right - s.left + 8;
		const x = droite + LARGEUR_SOUS_BULLE <= s.width - 8 ? droite : Math.max(8, b.left - s.left - LARGEUR_SOUS_BULLE - 8);
		// Sur un écran étroit, la seconde bulle passe sous le terme, par-dessus la première.
		const etroit = s.width < LARGEUR_BULLE + LARGEUR_SOUS_BULLE + 40;
		sousBulle = { type, x: etroit ? 16 : x, y: etroit ? r.bottom - s.top + 6 : r.top - s.top - 10 };
	}
	// Bande d'une jauge, en centièmes de sa largeur : la moitié centrale et la valeur, avec de l'air de chaque côté.
	function bandeDe(b) {
		const pad = (b.q3 - b.q1) * 0.6 || Math.abs(b.v) * 0.2 || 1;
		const lo = Math.min(b.q1, b.v) - pad;
		const hi = Math.max(b.q3, b.v) + pad;
		const x = (v) => (100 * (v - lo)) / (hi - lo);
		return { q1: x(b.q1), q3: x(b.q3), med: x(b.med), v: x(b.v) };
	}
	const SIGNE_POSITION = { 'au-dessus': '▲', dans: '●', 'au-dessous': '▼' };

	// ---------------------------------------------------------------- qui tient la compétence (demande de T du 20 novembre)
	// Second mode de lecture : on choisit une politique publique ; chaque commune prend la couleur de la structure qui en
	// exerce la compétence (registre des groupements, ou la loi quand aucun ne la déclare). Deux structures voisines n'ont
	// jamais la même couleur ; leurs noms sont écrits sur la carte et dans la légende. Les lieux de la question s'effacent :
	// une lecture à la fois.
	let lecture = $state('question'); // 'question' | 'competence'
	let politiqueId = $state(null);
	let competences = $state(memoire.competences);
	const enCompetence = $derived(lecture === 'competence');
	const politiquesTheme = $derived([...new Set((mode.questions ?? []).flatMap((q) => q.politiques ?? []))]);
	const polComp = $derived(enCompetence ? (competences?.politiques.find((p) => p.id === politiqueId) ?? null) : null);
	const porteurDe = $derived(polComp ? new Map(competences.communes.map((c, i) => [c, polComp.par_commune[i]])) : null);
	const communesLoi = $derived(new Set((polComp?.loi ?? []).map((i) => competences.communes[i])));
	const communesIncertaines = $derived(new Set((polComp?.incertaines ?? []).map((i) => competences.communes[i])));
	const listePorteurs = (v) => (v === null || v === undefined ? [] : Array.isArray(v) ? v : [v]);
	const porteur = (k) => competences?.porteurs[k] ?? null;
	// « CC du Montbardois - … » : la première partie suffit ; « Syndicat mixte » et « Syndicat intercommunal » en sigle.
	const nomCourt = (n) => court(n).replace(/^Syndicat mixte\b/, 'SM').replace(/^Syndicat intercommunal\b/, 'SI');
	function politiqueParDefaut() {
		return question?.politiques?.[0] ?? politiquesTheme[0] ?? politiqueId ?? 'eau';
	}
	function chargerCompetences() {
		if (!competences) demander('competences', resolve('/cartes/competences.json')).then((x) => (competences = memoire.competences = x));
	}
	function changerLecture(l) {
		if (l === lecture) return;
		lecture = l;
		if (l === 'competence') {
			politiqueId = politiqueParDefaut();
			chargerCompetences();
			lieuChoisi = null;
		}
		fermerBulle();
		if (perimetre?.id?.startsWith('porteur:')) perimetre = null;
		ecrireAdresse();
	}
	function changerPolitique(id) {
		politiqueId = id;
		if (perimetre?.id?.startsWith('porteur:')) perimetre = null;
		ecrireAdresse();
	}
	// Teinte d'une structure : une des quatre teintes, ou la même hachurée au-delà (validées pour la vision des couleurs).
	function teintePorteur(k) {
		const s = polComp?.couleurs[k];
		if (s === undefined) return 'var(--salle-neutre)';
		return s < competences.teintes ? `var(--salle-porteur-${s})` : `url(#s-porteur-h${s % competences.teintes})`;
	}
	function teinteCompetence(c) {
		if (!porteurDe) return 'var(--carte-fond)';
		const v = porteurDe.get(c.c);
		if (v === undefined || v === null) return 'url(#s-hachure-absent)';
		if (Array.isArray(v)) return `var(--salle-plusieurs-${Math.min(v.length, 4)})`;
		return v === 0 ? 'url(#s-porteur-soi)' : teintePorteur(v);
	}
	// Ce que montre le cadre : chaque structure et ses communes vues, les communes partagées, celles qui l'exercent
	// elles-mêmes, celles dont on ne sait rien. Légende par ordre alphabétique (aucun rang).
	const vuesCompetence = $derived.by(() => {
		if (!porteurDe) return null;
		const parPorteur = new Map();
		const partagees = new Map(); // structure → communes vues qu'elle partage
		const plusieurs = [0, 0, 0, 0, 0]; // communes vues tenues par 2, 3, 4 structures et plus
		let soi = 0;
		let aucune = 0;
		for (const c of communesVues) {
			if (!dansCadre(boites.get(c.c))) continue;
			const v = porteurDe.get(c.c);
			if (v === undefined || v === null) aucune++;
			else if (Array.isArray(v)) {
				plusieurs[Math.min(v.length, 4)]++;
				for (const k of v) if (k !== 0) partagees.set(k, (partagees.get(k) ?? 0) + 1);
			} else if (v === 0) soi++;
			else parPorteur.set(v, (parPorteur.get(v) ?? 0) + 1);
		}
		const porteurs = [...new Set([...parPorteur.keys(), ...partagees.keys()])]
			.map((k) => ({ k, nom: porteur(k)?.nom ?? '', n: parPorteur.get(k) ?? 0, partagees: partagees.get(k) ?? 0 }))
			.sort((a, b) => a.nom.localeCompare(b.nom, 'fr'));
		return { porteurs, plusieurs: plusieurs.map((n, i) => ({ i, n })).filter((x) => x.n), soi, aucune };
	});
	// Souligner sur la carte les communes d'une structure (celles qu'elle tient seule et celles qu'elle partage).
	function montrerPorteur(k) {
		if (perimetre?.id === `porteur:${k}`) return (perimetre = null);
		const codes = competences.communes.filter((c) => listePorteurs(porteurDe.get(c)).includes(k));
		montrerPerimetre({ id: `porteur:${k}`, nom: porteur(k)?.nom ?? '', codes });
	}
	// Pastille de légende : la teinte de la structure, hachurée au-delà des quatre teintes.
	function pastille(k) {
		const s = polComp?.couleurs[k] ?? 0;
		const n = competences?.teintes ?? 4;
		const t = `var(--salle-porteur-${s % n})`;
		return s < n ? t : `repeating-linear-gradient(135deg, ${t} 0 3px, var(--carte-fond) 3px 5px)`;
	}
	// Sur le territoire de la page : qui exerce la compétence, commune par commune.
	const competenceIci = $derived.by(() => {
		if (!porteurDe || !fond) return null;
		const codes = fond.communes.filter(membre).map((c) => c.c);
		const par = new Map();
		let aucune = 0;
		let partagees = 0;
		for (const c of codes) {
			const v = porteurDe.get(c);
			if (v === undefined || v === null) aucune++;
			if (Array.isArray(v)) partagees++;
			for (const k of listePorteurs(v)) {
				const x = par.get(k) ?? { k, seule: 0, partagee: 0 };
				if (Array.isArray(v)) x.partagee++;
				else x.seule++;
				par.set(k, x);
			}
		}
		const porteurs = [...par.values()].sort((a, b) => (a.k === 0) - (b.k === 0) || (porteur(a.k)?.nom ?? '').localeCompare(porteur(b.k)?.nom ?? '', 'fr'));
		const ici = new Set(par.keys());
		const transferts = (polComp.transferts ?? []).filter(([a, b]) => ici.has(a) || ici.has(b));
		const emboites = (polComp.emboites ?? []).filter(([a, b]) => ici.has(a) && ici.has(b));
		return { total: codes.length, porteurs, aucune, partagees, transferts, emboites, loi: codes.filter((c) => communesLoi.has(c)).length, incertaines: codes.filter((c) => communesIncertaines.has(c)).length };
	});
	// Dans le département : combien de structures l'exercent, et comment les communes se répartissent.
	const competenceDepartement = $derived.by(() => {
		if (!polComp) return null;
		let soi = 0;
		let aucune = 0;
		let partagees = 0;
		const ks = new Set();
		for (const v of polComp.par_commune) {
			if (v === null) aucune++;
			else if (Array.isArray(v)) partagees++;
			else if (v === 0) soi++;
			for (const k of listePorteurs(v)) if (k !== 0) ks.add(k);
		}
		return { structures: ks.size, soi, aucune, partagees, total: polComp.par_commune.length };
	});
	const pluriel = (n, mot, pl = `${mot}s`) => `${nombre(n)} ${n > 1 ? pl : mot}`;
	// Seule l'initiale passe en minuscule : les sigles (GEMAPI) restent écrits comme leur source les écrit.
	const minusculeInitiale = (x) => x.charAt(0).toLocaleLowerCase('fr') + x.slice(1);

	// ---------------------------------------------------------------- fiche ancrée (piste 3, arbitrée le 20 novembre)
	// La fiche du territoire de la page, posée sur la carte et reliée à lui par un trait : ce qu'il tient, ses moyens,
	// qui décide, avec qui, qui le contrôle. Elle reste ouverte pendant qu'on déplace la carte ; le trait suit.
	let ficheOuverte = $state(false);
	let ficheRubrique = $state('tient');
	let ficheEl = $state();
	const RUBRIQUES_FICHE = [
		['tient', 'Qui exerce quoi'],
		['moyens', 'Ses moyens'],
		['decide', 'Qui décide'],
		['avec', 'Ses groupements'],
		['controle', 'Qui contrôle'],
	];
	let ficheACadrer = false;
	function ouvrirFiche() {
		ficheOuverte = true;
		ficheACadrer = true;
		chargerCompetences();
	}
	function fermerFiche() {
		ficheOuverte = false;
		if (bulle?.j?.startsWith('moyen:')) fermerBulle();
	}
	function voirCompetence(id) {
		if (!enCompetence) changerLecture('competence');
		changerPolitique(id);
		if (telephone) fermerFiche(); // au téléphone, la fiche couvre la carte : on la ferme pour la montrer
	}
	// Point d'ancrage : le centre du territoire, en pixels de la carte (suit chaque image : quelques nombres).
	const ancre = $derived.by(() => {
		if (!ficheOuverte || !largeurPx) return null;
		const p = echelle === 'commune' ? parCode.get(t.code) : echelle === 'epci' ? centresEpci.get(t.code) : { x: C.largeur / 2, y: C.hauteur / 2 };
		return p ? { x: ((p.x - vue.x) / vue.l) * largeurPx, y: ((p.y - vue.y) / vue.h) * hauteurPx } : null;
	});
	let ficheBoite = $state(null);
	// Carte étroite (fenêtre moyenne, téléphone) : la fiche se pose en bas, à la place de la légende ; au téléphone, en
	// bas de l'écran, sans trait (la carte y est trop petite pour la porter).
	const ficheBasse = $derived(largeurPx > 0 && largeurPx < 640);
	let telephone = $state(false);
	$effect(() => {
		const m = matchMedia('(max-width: 760px)');
		const suivre = () => (telephone = m.matches);
		suivre();
		m.addEventListener('change', suivre);
		return () => m.removeEventListener('change', suivre);
	});
	const traitFiche = $derived.by(() => {
		const a = ancre;
		const b = ficheBoite;
		if (!a || !b || telephone || a.x < 0 || a.x > largeurPx || a.y < 0 || a.y > hauteurPx) return null;
		if (ficheBasse) return a.y < b.y - 8 ? { x1: Math.max(b.x + 20, Math.min(a.x, b.x + b.l - 20)), y1: b.y, ...a } : null;
		return a.x < b.x - 8 ? { x1: b.x, y1: b.y + 26, ...a } : null;
	});
	$effect(() => {
		if (!ficheEl) return (ficheBoite = null);
		const o = new ResizeObserver(() => (ficheBoite = { x: ficheEl.offsetLeft, y: ficheEl.offsetTop, l: ficheEl.offsetWidth, h: ficheEl.offsetHeight }));
		o.observe(ficheEl);
		return () => o.disconnect();
	});
	// À l'ouverture, si la fiche ou la légende couvre le territoire, la carte glisse pour le montrer dans la place libre :
	// à gauche de la fiche, au-dessus de la légende (pas au téléphone, faute de place).
	$effect(() => {
		const b = ficheBoite;
		const a = ancre;
		if (!b || !a || !ficheACadrer) return;
		untrack(() => {
			ficheACadrer = false;
			if (telephone) return;
			const haut = hautRepere + 16;
			let vise;
			if (ficheBasse) {
				// Fiche posée en bas : le territoire au milieu de la bande libre au-dessus d'elle.
				if (a.y > haut && a.y < b.y - 30 && a.x > 16 && a.x < largeurPx - 60) return;
				vise = { x: largeurPx / 2, y: (haut + b.y) / 2 };
			} else {
				const leg = conteneur?.querySelector('.salle__legende');
				const l = leg ? { y: leg.offsetTop, d: leg.offsetLeft + leg.offsetWidth } : null;
				const bas = l ? l.y - 12 : hauteurPx - 16;
				if (a.x > 16 && a.x < b.x - 40 && a.y > haut && a.y < hauteurPx - 16 && !(l && a.x < l.d + 12 && a.y > l.y - 12)) return;
				vise = bas - haut > 80 ? { x: b.x * 0.5, y: (haut + bas) / 2 } : { x: ((l?.d ?? 0) + b.x) / 2, y: hauteurPx / 2 };
			}
			voler({ ...vue, x: vue.x + ((a.x - vise.x) * vue.l) / largeurPx, y: vue.y + ((a.y - vise.y) * vue.h) / hauteurPx }, 520);
		});
	});
	const nomActeur = (id) => chaines?.acteurs?.[id]?.nom ?? communActeurs?.acteurs?.[id]?.nom ?? null;
	function pastilleDe(p, k) {
		const s = p.couleurs[k] ?? 0;
		const n = competences?.teintes ?? 4;
		const c = `var(--salle-porteur-${s % n})`;
		return s < n ? c : `repeating-linear-gradient(135deg, ${c} 0 3px, var(--carte-fond) 3px 5px)`;
	}
	// Ce que tient le territoire : pour chaque politique, qui l'exerce sur ses communes.
	const tientIci = $derived.by(() => {
		if (!competences || !fond) return null;
		const codes = new Set(fond.communes.filter(membre).map((c) => c.c));
		const idx = competences.communes.flatMap((c, i) => (codes.has(c) ? [i] : []));
		const soi = echelle === 'epci' ? `g:${t.code}` : null;
		return competences.politiques.map((p) => {
			const compte = new Map();
			let aucune = 0;
			let partagees = 0;
			for (const i of idx) {
				const v = p.par_commune[i];
				if (v === null || v === undefined) aucune++;
				else if (Array.isArray(v)) partagees++;
				else compte.set(v, (compte.get(v) ?? 0) + 1);
			}
			const porteurs = [...compte].map(([k, n]) => ({ k, n, nom: k === 0 ? null : porteur(k)?.nom, elle: k !== 0 && porteur(k)?.id === soi })).sort((a, b) => b.n - a.n || a.k - b.k);
			// Toutes les structures présentes, qu'elles tiennent seules des communes ou les partagent.
			const toutes = new Set();
			for (const i of idx) for (const k of [p.par_commune[i]].flat()) if (typeof k === 'number' && k !== 0) toutes.add(k);
			const elles = compte.get(0) ?? 0;
			let texte;
			const seul = porteurs.length === 1 && !partagees && !aucune ? porteurs[0] : null;
			if (seul) texte = seul.k === 0 ? (echelle === 'commune' ? 'elle-même' : 'chaque commune') : seul.elle ? 'elle-même' : nomCourt(seul.nom);
			else if (echelle === 'commune' && partagees) texte = `${pluriel(toutes.size, 'structure')} à la fois`;
			else if (!toutes.size && !elles) texte = 'aucune structure connue';
			else
				texte = [
					toutes.size === 1 ? nomCourt(porteur([...toutes][0])?.nom ?? '') : toutes.size ? pluriel(toutes.size, 'structure') : null,
					elles ? `${pluriel(elles, 'commune')} elle${elles > 1 ? 's' : ''}-même${elles > 1 ? 's' : ''}` : null,
					partagees ? `${pluriel(partagees, 'commune')} partagée${partagees > 1 ? 's' : ''}` : null,
					aucune ? `${nombre(aucune)} sans structure connue` : null,
				]
					.filter(Boolean)
					.join(' ; ');
			return { id: p.id, titre: p.titre, pivot: p.pivot, texte, pastille: seul && seul.k !== 0 ? pastilleDe(p, seul.k) : null, soi: seul?.k === 0 };
		});
	});
	// Noms des structures écrits sur leur territoire : à la commune la plus proche du centre de leurs communes vues, par
	// ordre d'étendue (un ordre d'écriture, pas un rang publié), sans chevauchement.
	const etiquettesPorteurs = $derived.by(() => {
		if (!porteurDe || !largeurPx) return [];
		const groupes = new Map();
		for (const c of communesVues) {
			const v = porteurDe.get(c.c);
			if (typeof v !== 'number' || v === 0 || !dansCadre(boites.get(c.c))) continue;
			const g = groupes.get(v) ?? { k: v, communes: [], x: 0, y: 0 };
			g.communes.push(c);
			g.x += c.x;
			g.y += c.y;
			groupes.set(v, g);
		}
		const taille = 12.5 / pxPalier;
		const prises = [];
		const sortie = [];
		for (const g of [...groupes.values()].sort((a, b) => b.communes.length - a.communes.length || a.k - b.k)) {
			const mx = g.x / g.communes.length;
			const my = g.y / g.communes.length;
			const centre = g.communes.reduce((a, c) => (Math.hypot(c.x - mx, c.y - my) < Math.hypot(a.x - mx, a.y - my) ? c : a));
			const n = nomCourt(porteur(g.k)?.nom ?? '');
			const l = n.length * taille * 0.6;
			const b = boites.get(centre.c);
			if (g.communes.length < 2 && l > (b[2] - b[0]) * 1.6) continue; // une seule commune trop petite pour son nom
			const be = [centre.x - l / 2, centre.y - taille, centre.x + l / 2, centre.y + taille * 0.45];
			if (prises.some((p) => !(be[2] < p[0] || be[0] > p[2] || be[3] < p[1] || be[1] > p[3]))) continue;
			prises.push(be);
			sortie.push({ k: g.k, n, x: centre.x, y: centre.y, taille });
			if (sortie.length >= 16) break;
		}
		return sortie;
	});

	// Registre des questions (lieux de chaque rôle) : un fichier commun, demandé une fois.
	let registreQuestions = $state(memoire.questions);
	const specQuestion = $derived(registreQuestions?.themes?.[mode.id]?.find((q) => q.id === question?.id) ?? null);

	// ---------------------------------------------------------------- données chargées après l'affichage
	let fond = $state(memoire.fond);
	let couches = $state({ ...memoire.couches });
	let lieux = $state(memoire.lieux);
	let photos = $state(memoire.photos);
	let definitions = $state(memoire.definitions);
	let quartiers = $state(memoire.quartiers[untrack(() => t.slug)] ?? null);
	// H2 (INP) : un geste se peint d'abord (bouton enfoncé, liste ouverte) ; le travail lourd vient à l'image suivante.
	// Repli à 120 ms : une page qui ne dessine pas (onglet ou panneau masqué) suit tout de même l'onglet choisi.
	const apresImage = () =>
		new Promise((r) => {
			requestAnimationFrame(() => setTimeout(r, 0));
			setTimeout(r, 120);
		});
	// Couche dessinée : la précédente reste à l'écran tant que la suivante charge, sans teinte d'attente ; la nouvelle
	// est posée après l'image qui suit le geste, en un seul recoloriage. Carte, légende et survol la suivent ensemble.
	let dessinee = $state('');
	const vueCouche = $derived(dessinee ? (C.dimensions.flatMap((m) => m.couches).find((x) => x.slug === dessinee) ?? null) : null);
	const donnees = $derived(vueCouche ? (couches[vueCouche.slug] ?? null) : null);

	async function chargerCouche(slug) {
		if (!slug || couches[slug]) return;
		const c = await demander(`c:${slug}`, resolve('/cartes/couches/[slug].json', { slug }));
		if (c) {
			memoire.couches[slug] = c;
			couches = { ...couches, [slug]: c };
		}
	}
	let jeton = 0;
	$effect(() => {
		const s = couche?.slug ?? '';
		const n = ++jeton;
		chargerCouche(s).then(async () => {
			if (n !== jeton) return;
			if (fond && dessinee) await apresImage(); // première couche de la page : tout de suite
			if (n === jeton) dessinee = s;
		});
	});
	async function ouvrirDefinitions() {
		if (definitions) return;
		definitions = memoire.definitions = await demander('definitions', resolve('/cartes/definitions.json'));
	}
	$effect(() => {
		if (!voirQuartiers || quartiers || !C.quartiers) return;
		demander(`q:${t.slug}`, resolve('/cartes/quartiers/[slug].json', { slug: t.slug })).then((q) => {
			memoire.quartiers[t.slug] = q;
			quartiers = q;
		});
	});

	// ---------------------------------------------------------------- géographie
	const echelle = $derived(t.type); // commune, epci ou departement
	const parCode = $derived(new Map((fond?.communes ?? []).map((c) => [c.c, c])));
	const nomEpci = $derived(new Map((fond?.intercommunalites ?? []).map((e) => [e.c, e])));
	const membre = (c) => (echelle === 'commune' ? c.c === t.code : echelle === 'epci' ? c.e === t.code : true);
	// Rattachement : l'intercommunalité dont relève le territoire de la page ; la carte la souligne, le reste s'efface un
	// peu. Les voisines ne sont pas mises en avant : être voisines ne dit aucun lien.
	const parente = $derived(echelle === 'commune' ? (parCode.get(t.code)?.e ?? null) : echelle === 'epci' ? t.code : null);
	const membresEpci = $derived.by(() => {
		const m = new Map();
		for (const c of fond?.communes ?? []) m.set(c.e, (m.get(c.e) ?? 0) + 1);
		return m;
	});
	const court = (n) => n.split(' - ')[0]; // « CA Beaune, Côte et Sud - Communauté … » : la première partie suffit
	// Vue par intercommunalité (de loin), une couche se lit par intercommunalité quand ses valeurs se recalculent
	// depuis leurs communes (RG10) ; sinon, chaque commune garde sa valeur, sans ses limites.
	const parEpci = $derived(niveau === 'epci' && Boolean(donnees?.epci));
	const valeurDe = (c) => (!donnees ? undefined : parEpci ? donnees.epci.valeurs[c.e] : donnees.valeurs[c.c]);
	const classes = $derived(parEpci ? donnees?.epci : donnees);
	function teinte(c) {
		if (enCompetence) return teinteCompetence(c);
		if (!donnees) return 'var(--carte-fond)';
		if (vueCouche.mode === 'symboles') return 'var(--salle-neutre)';
		const v = valeurDe(c);
		if (v && 'k' in v) return `var(${classes.classes[v.k].teinte})`;
		return v?.m === 'Secret statistique' ? 'url(#s-hachure-secret)' : 'url(#s-hachure-absent)';
	}
	// Centres des intercommunalités : moyenne des centres de leurs communes du département.
	const centresEpci = $derived.by(() => {
		const m = new Map();
		for (const c of fond?.communes ?? []) {
			const x = m.get(c.e) ?? { x: 0, y: 0, n: 0 };
			m.set(c.e, { x: x.x + c.x, y: x.y + c.y, n: x.n + 1 });
		}
		return new Map([...m].map(([k, v]) => [k, { x: v.x / v.n, y: v.y / v.n }]));
	});

	// ---------------------------------------------------------------- caméra
	let largeurPx = $state(0);
	let hauteurPx = $state(0);
	const rapport = $derived(largeurPx && hauteurPx ? largeurPx / hauteurPx : 1.3);
	const cible = $derived(cadrer(echelle === 'commune' ? unir([C.cadre, C.autour && interieur(C.autour, C.cadre)]) : C.cadre, rapport, C, echelle === 'departement' ? 0.03 : 0.1));
	// Pour une commune : le voisinage, sans s'éloigner au point de la perdre de vue.
	function interieur(autour, propre) {
		const l = Math.min(autour[2] - autour[0], (propre[2] - propre[0]) * 3.2);
		const h = Math.min(autour[3] - autour[1], (propre[3] - propre[1]) * 3.2);
		const cx = (propre[0] + propre[2]) / 2;
		const cy = (propre[1] + propre[3]) / 2;
		return [cx - l / 2, cy - h / 2, cx + l / 2, cy + h / 2];
	}
	let vue = $state(untrack(() => memoire.cadre ?? cadrer(d.carte.cadre, 1.3, d.carte, 0.1)));
	const pxParUnite = $derived(largeurPx ? largeurPx / vue.l : 0.4);
	const zoom = $derived(C.largeur / vue.l);
	// Échelle arrondie au huitième d'octave : lieux, noms et symboles se replacent par paliers (9 %), pas à chaque image
	// d'un mouvement de caméra (H2).
	const pxPalier = $derived(2 ** (Math.round(Math.log2(pxParUnite) * 8) / 8));
	const zoomPalier = $derived(largeurPx ? (C.largeur * pxPalier) / largeurPx : zoom);
	// ---------------------------------------------------------------- niveaux : de l'intercommunalité à la commune
	// Chaque territoire est rattaché à un plus grand, et la carte le traduit par le zoom : de loin, les
	// intercommunalités d'un seul tenant, sans leurs limites internes ; de près, les communes. Seuil tenu à l'écran :
	// sous 100 m par pixel, une commune moyenne du département (3,5 km de large) dépasse 35 pixels.
	const SEUIL_COMMUNES = 100;
	const metresParPixel = (v) => ((fond?.metres_par_unite ?? 70) * v.l) / (largeurPx || 800);
	const niveau = $derived(metresParPixel(vue) < SEUIL_COMMUNES ? 'commune' : 'epci');
	function allerNiveau(n) {
		if (n === niveau) return;
		const centre = { x: vue.x + vue.l / 2, y: vue.y + vue.h / 2 };
		const largeurPour = (mpp) => (mpp * (largeurPx || 800)) / (fond?.metres_par_unite ?? 70);
		const autour = (l) => ({ x: centre.x - l / 2, y: centre.y - l / rapport / 2, l, h: l / rapport });
		if (n === 'epci') {
			const dep = cadrer([0, 0, C.largeur, C.hauteur], rapport, C, 0.03);
			voler(metresParPixel(dep) >= SEUIL_COMMUNES * 1.1 ? dep : autour(largeurPour(SEUIL_COMMUNES * 1.3)));
		} else voler(metresParPixel(cible) < SEUIL_COMMUNES * 0.9 ? cible : autour(largeurPour(SEUIL_COMMUNES * 0.6)));
	}
	let anime = 0;
	function voler(vers, duree = 720) {
		cancelAnimationFrame(anime);
		const depuis = { ...vue };
		const reduit = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
		if (reduit || !duree) {
			vue = vers;
			return;
		}
		let t0 = null;
		const pas = (now) => {
			if (t0 === null) {
				// Première image : rien ne bouge encore, le geste (bouton, clic) se peint d'abord (H2).
				t0 = now;
				anime = requestAnimationFrame(pas);
				return;
			}
			const k = Math.min(1, (now - t0) / duree);
			vue = entre(depuis, vers, k);
			if (k < 1) anime = requestAnimationFrame(pas);
		};
		anime = requestAnimationFrame(pas);
	}
	// Premier cadrage quand la taille de la carte est connue, puis à chaque changement de territoire.
	let cadree = null;
	$effect(() => {
		const c = cible;
		if (!largeurPx) return;
		if (cadree === t.code) return;
		const premiere = cadree === null;
		cadree = t.code;
		untrack(() => voler(c, premiere && !memoire.cadre ? 0 : 760));
	});
	// La carte change de proportions (fenêtre, barre d'adresse d'un téléphone) : même centre, même largeur vue ; la
	// caméra ne revient pas au départ.
	$effect(() => {
		const r = rapport;
		untrack(() => {
			if (!largeurPx || Math.abs(vue.l / vue.h - r) < 0.005) return;
			const cy = vue.y + vue.h / 2;
			vue = { ...vue, y: cy - vue.l / r / 2, h: vue.l / r };
		});
	});
	$effect(() => {
		memoire.cadre = vue;
	});
	function zoomer(f, cx, cy) {
		const l = Math.min(C.largeur * 1.6, Math.max(60, vue.l / f));
		const h = l / rapport;
		const x = cx ?? vue.x + vue.l / 2;
		const y = cy ?? vue.y + vue.h / 2;
		const kx = cx === undefined ? 0.5 : (cx - vue.x) / vue.l;
		const ky = cy === undefined ? 0.5 : (cy - vue.y) / vue.h;
		voler({ x: x - l * kx, y: y - h * ky, l, h }, 260);
	}

	// ---------------------------------------------------------------- interactions sur la carte
	let svg = $state();
	let conteneur = $state();
	let survol = $state(null); // { type: 'commune' | 'lieu' | 'quartier', ... }
	let ficheAGauche = $state(false); // fiche de survol rangée à gauche quand le pointeur vise le coin droit
	let hautRepere = $state(0);
	let lieuChoisi = $state(null); // lieu dont la fenêtre est ouverte dans le panneau (organisme, employeur, gare, monument)
	let panneau = $state();
	let saisie = $state(false);
	let legendeOuverte = $state(true); // repliée d'emblée sur une carte étroite, où elle cacherait le territoire
	const pointeurs = new Map();
	let geste = null;
	const versCarte = (ev) => {
		const r = svg.getBoundingClientRect();
		return { x: vue.x + ((ev.clientX - r.left) / r.width) * vue.l, y: vue.y + ((ev.clientY - r.top) / r.height) * vue.h };
	};
	function presser(ev) {
		svg.setPointerCapture?.(ev.pointerId);
		pointeurs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
		cancelAnimationFrame(anime);
		visee = null;
		geste = { depart: { ...vue }, px: ev.clientX, py: ev.clientY, bouge: false, cible: ev.target, ecart: null };
		if (pointeurs.size === 2) {
			const [a, b] = [...pointeurs.values()];
			geste.ecart = Math.hypot(a.x - b.x, a.y - b.y);
			geste.milieu = { clientX: (a.x + b.x) / 2, clientY: (a.y + b.y) / 2 };
			geste.bouge = true;
		}
	}
	function bouger(ev) {
		if (!geste) {
			survol = identifier(ev.target);
			// La fiche de lecture reste sur le côté, jamais sous le pointeur : ce qu'on vise reste visible.
			const r = conteneur.getBoundingClientRect();
			ficheAGauche = ev.clientX - r.left > r.width - 340 && ev.clientY - r.top < 280;
			return;
		}
		pointeurs.set(ev.pointerId, { x: ev.clientX, y: ev.clientY });
		const u = vue.l / svg.getBoundingClientRect().width;
		if (pointeurs.size === 2 && geste.ecart) {
			const [a, b] = [...pointeurs.values()];
			const f = Math.hypot(a.x - b.x, a.y - b.y) / geste.ecart;
			const m = versCarte(geste.milieu);
			const l = Math.min(C.largeur * 1.6, Math.max(60, geste.depart.l / f));
			vue = { x: m.x - ((m.x - geste.depart.x) * l) / geste.depart.l, y: m.y - ((m.y - geste.depart.y) * l) / geste.depart.l, l, h: l / rapport };
			return;
		}
		const dx = (geste.px - ev.clientX) * u;
		const dy = (geste.py - ev.clientY) * u;
		if (Math.abs(geste.px - ev.clientX) + Math.abs(geste.py - ev.clientY) > 5) geste.bouge = true;
		if (geste.bouge) {
			survol = null;
			saisie = true;
			vue = { ...geste.depart, x: geste.depart.x + dx, y: geste.depart.y + dy };
		}
	}
	function relacher(ev) {
		pointeurs.delete(ev.pointerId);
		const g = geste;
		if (pointeurs.size) return;
		geste = null;
		saisie = false;
		if (!g || g.bouge) return;
		const x = identifier(g.cible);
		if (x?.type === 'lieu') choisirLieu(x.lieu, false);
		else if (x?.href) goto(x.href + adresse(), { reset: false });
		else if (x?.type === 'commune' || x?.type === 'epci') ouvrirFiche(); // son propre territoire : sa fiche
	}
	// La molette zoome vers le pointeur, sans touche à tenir. Les crans rapprochés partent du cadre déjà visé, pas de
	// l'image en cours : la carte suit la main sans à-coups. Lignes (Firefox) et pages sont ramenées en pixels.
	let visee = null;
	let viseeQuand = 0;
	function molette(ev) {
		ev.preventDefault();
		const r = svg.getBoundingClientRect();
		const kx = (ev.clientX - r.left) / r.width;
		const ky = (ev.clientY - r.top) / r.height;
		const d = ev.deltaY * (ev.deltaMode === 1 ? 33 : ev.deltaMode === 2 ? 400 : 1);
		const f = Math.exp(-Math.max(-240, Math.min(240, d)) * 0.0022);
		const maintenant = performance.now();
		const base = visee && maintenant - viseeQuand < 240 ? visee : vue;
		const l = Math.min(C.largeur * 1.6, Math.max(60, base.l / f));
		const h = l / rapport;
		visee = { x: base.x + kx * base.l - l * kx, y: base.y + ky * base.h - h * ky, l, h };
		viseeQuand = maintenant;
		voler(visee, 180);
	}
	// Ce que désigne l'élément sous le pointeur, et où mène un clic : le territoire du niveau affiché.
	function identifier(el) {
		const z = el?.closest?.('[data-z]')?.dataset.z;
		if (z) {
			const zone = zonesParId.get(z);
			return zone ? { type: 'zone', zone } : null;
		}
		const l = el?.closest?.('[data-p]')?.dataset.p;
		if (l) {
			const lieu = poiParId.get(l);
			return lieu ? { type: 'lieu', lieu } : null;
		}
		const q = el?.dataset?.q;
		if (q) return { type: 'quartier', code: q };
		const code = el?.dataset?.c;
		const c = code ? parCode.get(code) : null;
		if (!c) return null;
		const e = nomEpci.get(c.e);
		// Lecture des compétences : la couleur est celle de chaque commune, à toutes les échelles.
		if (niveau === 'epci' && e && !enCompetence) return { type: 'epci', c, e, href: echelle === 'epci' && e.c === t.code ? null : lienTerritoire('epci', e.s) };
		return { type: 'commune', c, e, href: echelle === 'commune' && c.c === t.code ? null : lienTerritoire('commune', c.s) };
	}

	// ---------------------------------------------------------------- adresse : mode, couche, calques
	function adresse() {
		const p = new URLSearchParams();
		if (modeId !== C.dimensions[0].id) p.set('m', modeId);
		if (question && question.id !== mode.questions?.[0]?.id) p.set('q', question.id);
		if (couche && couche.slug !== (question?.couches[0] ?? mode.couches[0]?.slug)) p.set('c', couche.slug);
		if (!voirLieux) p.set('lieux', 'non');
		if (enCompetence) {
			p.set('l', 'competence');
			if (politiqueId) p.set('p', politiqueId);
		}
		const s = p.toString();
		return s ? `?${s}` : '';
	}
	function ecrireAdresse() {
		const u = new URL(location.href);
		u.search = adresse();
		history.replaceState(history.state, '', u);
	}
	function changerMode(id) {
		modeId = id;
		const m = C.dimensions.find((x) => x.id === id);
		questionId = m?.questions?.[0]?.id ?? null;
		coucheSlug = m?.questions?.[0]?.couches[0] ?? m?.couches[0]?.slug ?? '';
		ouverte = null;
		lieuChoisi = null;
		masquees = {};
		sousVue = null;
		// Lecture des compétences : le thème choisi propose sa première politique publique.
		if (enCompetence) politiqueId = [...new Set((m?.questions ?? []).flatMap((q) => q.politiques ?? []))][0] ?? politiqueId;
		ecrireAdresse();
	}
	function changerQuestion(id) {
		const q = mode.questions?.find((x) => x.id === id);
		if (!q) return;
		questionId = id;
		coucheSlug = q.couches[0] ?? coucheSlug;
		ouverte = null;
		masquees = {};
		sousVue = null;
		lieuChoisi = null;
		ecrireAdresse();
	}
	function basculerLieux(oui = !voirLieux) {
		voirLieux = oui;
		ecrireAdresse();
	}
	function changerCouche(slug) {
		coucheSlug = slug;
		ecrireAdresse();
	}
	const lienGarde = (niveau, slug) => (slug ? lienTerritoire(niveau, slug) + adresse() : null);

	onMount(() => {
		const q = new URLSearchParams(location.search);
		const m = C.dimensions.find((x) => x.id === q.get('m'));
		if (m) modeId = m.id;
		const qu = (m ?? mode).questions?.find((x) => x.id === q.get('q')) ?? (m ?? mode).questions?.[0] ?? null;
		questionId = qu?.id ?? null;
		const c = (m ?? mode).couches.find((x) => x.slug === q.get('c'));
		coucheSlug = c?.slug ?? qu?.couches[0] ?? (m ?? mode).couches[0]?.slug ?? '';
		if (q.get('lieux') === 'non') voirLieux = lieuxCarte = false;
		if (q.get('l') === 'competence') {
			lecture = 'competence';
			politiqueId = q.get('p') || politiqueParDefaut();
			chargerCompetences();
		}
		if (conteneur.clientWidth < 560) legendeOuverte = false;
		// La molette zoome la carte : l'écoute ne peut pas être passive, la page défilerait aussi.
		svg.addEventListener('wheel', molette, { passive: false });
		if (!fond) demander('fond', resolve('/cartes/fond.json')).then((f) => (fond = memoire.fond = f));
		if (!lieux) demander('lieux', resolve('/cartes/lieux.json')).then((x) => (lieux = memoire.lieux = x));
		if (!R) demander('acteurs-carte', resolve('/cartes/acteurs.json')).then((x) => (R = memoire.acteursCarte = x));
		if (!registreQuestions) demander('questions', resolve('/cartes/questions.json')).then((x) => (registreQuestions = memoire.questions = x));
		if (!calques) demander('calques', resolve('/cartes/calques.json')).then((x) => (calques = memoire.calques = x ?? []));
		// Plan : son découpage et les grands axes, après le fond ; les carreaux, quand la carte s'en approche.
		if (!plan) demander('plan', resolve('/cartes/plan.json')).then((x) => (plan = memoire.plan = x));
		if (!axes) demander('axes', resolve('/cartes/plan/[cle].json', { cle: 'axes' })).then((x) => (axes = memoire.axes = x));
		return () => {
			cancelAnimationFrame(anime);
			svg?.removeEventListener('wheel', molette);
		};
	});
	$effect(() => {
		const oui = voirLieux;
		if (oui === untrack(() => lieuxCarte)) return;
		apresImage().then(() => {
			if (voirLieux === oui) lieuxCarte = oui;
		});
	});
	$effect(() => {
		const o = onglet;
		if (o === untrack(() => volet)) return;
		apresImage().then(() => {
			if (onglet === o) volet = o;
		});
	});
	$effect(() => {
		if ((volet !== 'acteurs' && !enCompetence && !ficheOuverte && !fenetre) || !d.politiques) return;
		const s = t.slug;
		const dossier = d.politiques;
		untrack(() => {
			if (!communActeurs)
				demander('acteurs-commun', resolve('/acteurs/commun.json')).then((x) => (communActeurs = memoire.communActeurs = x));
			if (!chaines)
				demander(`acteurs:${dossier}:${s}`, resolve('/acteurs/[dossier]/[slug].json', { dossier, slug: s })).then((x) => {
					if (x) memoire.acteurs[s] = x;
					if (t.slug === s) chaines = x;
				});
		});
	});
	function montrerPerimetre(p) {
		perimetre = p;
		if (p) {
			// Cadré sur le seul périmètre de l'acteur (un syndicat de cinq communes se voit, même depuis le département).
			const boites = p.codes.map((c) => parCode.get(c)).filter(Boolean).map((c) => boite(c.d));
			if (fond && boites.length) voler(cadrer(unir(boites), rapport, C, 0.25));
		}
	}
	// Même page, autre commune (navigation entre voisines) : ce qui tenait à la précédente est oublié.
	let slugPrecedent = untrack(() => t.slug);
	$effect.pre(() => {
		const s = t.slug;
		if (s === slugPrecedent) return;
		slugPrecedent = s;
		untrack(() => {
			quartiers = memoire.quartiers[s] ?? null;
			voirQuartiers = false;
			lieuChoisi = null;
			montres = {};
			perimetre = null;
			chaines = memoire.acteurs[s] ?? null;
			if (onglet === 'acteurs' && !d.politiques && !d.acteurs.length) onglet = volet = 'essentiel';
		});
	});
	function clavier(ev) {
		if (fenetre) return; // la fenêtre « Acteurs » a ses propres touches (Échap la ferme)
		const el = ev.target;
		if (['INPUT', 'SELECT', 'TEXTAREA'].includes(el?.tagName) || ev.ctrlKey || ev.metaKey || ev.altKey) return;
		const n = Number(ev.key);
		if (n >= 1 && n <= C.dimensions.length) changerMode(C.dimensions[n - 1].id);
		if (ev.key === 'Escape') {
			if (bulle) return fermerBulle();
			if (ficheOuverte) return fermerFiche();
			lieuChoisi = null;
			ouverte = null;
		}
		if (ev.key === 'l' || ev.key === 'L') basculerLieux();
		if (ev.key === 'c' || ev.key === 'C') changerLecture(enCompetence ? 'question' : 'competence');
		if (el === svg || (el instanceof Node && conteneur?.contains(el))) {
			const pas = vue.l * 0.12;
			const deplacer = { ArrowLeft: [-pas, 0], ArrowRight: [pas, 0], ArrowUp: [0, -pas], ArrowDown: [0, pas] }[ev.key];
			if (deplacer) {
				ev.preventDefault();
				voler({ ...vue, x: vue.x + deplacer[0], y: vue.y + deplacer[1] }, 180);
			}
			if (ev.key === '+' || ev.key === '=') zoomer(1.5);
			if (ev.key === '-') zoomer(1 / 1.5);
			if (ev.key === '0') voler(cible);
		}
	}

	// ---------------------------------------------------------------- ce qui est dans le cadre
	// Seules les communes vues (avec une marge) sont dessinées : une commune et ses voisines, une centaine de
	// contours au lieu des 698 du département ; moins de styles à calculer à l'ouverture et à chaque mouvement (H2).
	const boites = $derived(new Map((fond?.communes ?? []).map((c) => [c.c, boite(c.d)])));
	// Le champ ne change que lorsque la vue en sort ou s'y perd (zoom avant) : entre-temps, ni la liste des contours,
	// ni les lieux, ni les noms ne sont recalculés.
	let champPrecedent = null;
	const champ = $derived.by(() => {
		const v = vue;
		const c = champPrecedent;
		const g = Math.max(v.l, v.h) * 0.04;
		if (c && v.x - g >= c[0] && v.y - g >= c[1] && v.x + v.l + g <= c[2] && v.y + v.h + g <= c[3] && c[2] - c[0] < Math.max(v.l, v.h) * 2.6) return c;
		const m = Math.max(v.l, v.h) * 0.3;
		return (champPrecedent = [v.x - m, v.y - m, v.x + v.l + m, v.y + v.h + m]);
	});
	const dansChamp = (b) => b && b[2] >= champ[0] && b[0] <= champ[2] && b[3] >= champ[1] && b[1] <= champ[3];
	const communesVues = $derived((fond?.communes ?? []).filter((c) => dansChamp(boites.get(c.c))));
	// Cadre au repos : la légende et les noms des structures suivent la caméra quand elle s'arrête, pas à chaque image (H2).
	let vueRepos = $state(null);
	let minuteurRepos;
	$effect(() => {
		const v = vue;
		clearTimeout(minuteurRepos);
		minuteurRepos = setTimeout(() => (vueRepos = v), 160);
	});
	function dansCadre(b) {
		const v = vueRepos ?? vue;
		return b && b[2] >= v.x && b[0] <= v.x + v.l && b[3] >= v.y && b[1] <= v.y + v.h;
	}

	// ---------------------------------------------------------------- plan sous la commune (demande de T du 19 novembre)
	// BD TOPO de l'IGN. De loin, les autoroutes et les grandes rivières, discrètes, pour s'orienter ; sous 45 m par pixel,
	// les routes hiérarchisées, les voies ferrées et le tramway, l'eau, et les zones d'activité ou d'intérêt de la
	// question ; sous 30 m par pixel, les rues et leurs noms. Le plan passe au-dessus de l'aplat, qui s'efface en
	// s'approchant : la couleur garde la lecture de la couche, le plan donne les repères. Carreaux de 10 km demandés quand
	// la carte s'en approche (H2).
	const SEUIL_PLAN = 45;
	let plan = $state(memoire.plan);
	let axes = $state(memoire.axes);
	let tuiles = $state({ ...memoire.tuiles });
	const mpp = $derived(metresParPixel(vue));
	const detaille = $derived(mpp < SEUIL_PLAN);
	function clesDans(b) {
		if (!plan || !b) return [];
		const k = plan.carreau;
		const presents = new Set(plan.carreaux);
		const cles = [];
		for (let i = Math.floor(b[0] / k); i <= Math.floor(b[2] / k); i++) for (let j = Math.floor(b[1] / k); j <= Math.floor(b[3] / k); j++) if (presents.has(`${i}_${j}`)) cles.push(`${i}_${j}`);
		return cles;
	}
	const clesVues = $derived(detaille ? clesDans(champ) : []);
	function chargerTuiles(cles) {
		for (const cle of cles) {
			if (tuiles[cle]) continue;
			demander(`plan:${cle}`, resolve('/cartes/plan/[cle].json', { cle })).then((x) => {
				if (!x) return;
				memoire.tuiles[cle] = x;
				tuiles = { ...tuiles, [cle]: x };
			});
		}
	}
	$effect(() => {
		const cles = clesVues;
		untrack(() => chargerTuiles(cles));
	});
	const tuilesVues = $derived(clesVues.map((c) => [c, tuiles[c]]).filter(([, x]) => x));
	// Zones d'activité ou d'intérêt : seulement les natures que la question nomme, chacune rattachée à son rôle.
	const roleDeNature = $derived(new Map((specQuestion?.lieux ?? []).flatMap((g, i) => (g.zones ?? []).map((n) => [n, i]))));
	const zonesDe = (cle, tu) =>
		tu.zones.flatMap((z, k) => {
			const nature = plan.natures[z[1]];
			const role = roleDeNature.get(nature);
			if (role === undefined) return [];
			return [{ kind: 'zone', id: `${cle}:${k}`, categorie: plan.categories[z[0]], nature, n: z[2], x: z[3] * plan.echelle, y: z[4] * plan.echelle, ha: z[5], d: z[6], c: z[7] ?? null, role }];
		});
	const zonesVues = $derived(!enCompetence && plan && roleDeNature.size ? tuilesVues.flatMap(([cle, tu]) => zonesDe(cle, tu)).filter((z) => !masquees[z.role]) : []);
	const zonesParId = $derived(new Map(zonesVues.map((z) => [z.id, z])));
	const CATEGORIES_ZONES = { 'Administratif ou militaire': 'admin', 'Culture et loisirs': 'culture', 'Gestion des eaux': 'eau', 'Industriel et commercial': 'industrie', Religieux: 'culte', Santé: 'sante', 'Science et enseignement': 'enseignement', Sport: 'sport' };
	// Noms du plan, posés sans se chevaucher ni chevaucher ceux des communes : numéros des grandes routes, rivières, zones
	// de la question, puis rues (sous 30 m par pixel). Une étiquette plus large que la place est laissée.
	const nomsCommunes = $derived(new Set((fond?.communes ?? []).map((c) => c.n.toLocaleLowerCase('fr'))));
	const etiquettesPlan = $derived.by(() => {
		if (!plan || !axes || !largeurPx) return [];
		const e = plan.echelle;
		const u = 1 / pxPalier;
		const dans = (x, y) => x > champ[0] && x < champ[2] && y > champ[1] && y < champ[3];
		const cand = [];
		for (const [n, x, y, r] of axes.numeros) if (r === 1 || niveau === 'commune') cand.push({ type: 'route', n, x: x * e, y: y * e, a: 0, prio: r === 1 ? 9 : 8 });
		if (niveau === 'commune') for (const [n, x, y, a] of axes.rivieres) cand.push({ type: 'eau', n, x: x * e, y: y * e, a, prio: 6 });
		if (detaille) {
			for (const z of zonesVues) if (z.n && Math.sqrt(z.ha * 10000) / mpp > 26) cand.push({ type: 'zone', n: z.n, x: z.x, y: z.y, a: 0, prio: 7 });
			// Quartiers, hameaux et lieux-dits habités (BD TOPO, importance 1 à 6) : de près, les plus importants ; à
			// l'échelle des rues, tous. Ce sont les repères qu'un agent emploie (« les Grésilles », « Fontaine d'Ouche »).
			// À l'échelle des communes, les quartiers des villes (importance 2 et 3) ; à l'échelle des rues, aussi les hameaux
			// et lieux-dits. Un nom de commune n'est jamais répété : il est déjà posé avec sa commune.
			const quartier = plan.habitats?.indexOf('Quartier');
			for (const [, tu] of tuilesVues)
				for (const [n, x, y, k, i] of tu.lieux ?? []) {
					if (nomsCommunes.has(n.toLocaleLowerCase('fr'))) continue;
					if (palier !== 'rues' && !(k === quartier && i <= 3)) continue;
					cand.push({ type: 'lieu', n, x: x * e, y: y * e, a: 0, prio: 6.5 - i / 10 });
				}
			// Grandes zones du fond (hôpital, campus, stade, parc), à l'échelle des rues : nommées après tout le reste.
			if (palier === 'rues')
				for (const [, tu] of tuilesVues)
					for (const z of tu.zones) if (z[2] && !roleDeNature.has(plan.natures[z[1]]) && Math.sqrt(z[5] * 10000) / mpp > 70) cand.push({ type: 'fond', n: z[2], x: z[3] * e, y: z[4] * e, a: 0, prio: 3 });
			for (const [, tu] of tuilesVues)
				for (const [n, x, y, a, r] of tu.noms) {
					// Les noms de rues ne viennent qu'à l'échelle des rues : d'abord les grandes voies nommées, les autres
					// seulement tout près (sous 14 m par pixel). Ils restent petits et gris : ils situent, ils ne crient pas.
					if (r && palier !== 'rues') continue;
					if (r === 4 && mpp > 14) continue;
					cand.push({ type: r ? 'rue' : 'eau', n, x: x * e, y: y * e, a, prio: r === 0 ? 5 : r === 3 ? 4 : 2 });
				}
		}
		const prises = etiquettes.map((t) => {
			const l = t.n.length * t.taille * 0.56;
			return [t.x - l / 2, t.y - t.taille, t.x + l / 2, t.y + t.taille * 0.4];
		});
		const sortie = [];
		const vus = new Set();
		const poses = new Map();
		for (const c of cand.filter((c) => dans(c.x, c.y)).sort((a, b) => b.prio - a.prio)) {
			const taille = (c.type === 'route' ? 10 : c.type === 'rue' || c.type === 'fond' ? 9.5 : c.type === 'lieu' ? 10.5 : 11.5) * u;
			const l = (c.type === 'route' ? c.n.length * 0.62 + 0.9 : c.type === 'lieu' ? c.n.length * 0.68 : c.n.length * 0.53) * taille;
			const rad = (c.a * Math.PI) / 180;
			const w = Math.abs(Math.cos(rad)) * l + Math.abs(Math.sin(rad)) * taille;
			const h = Math.abs(Math.sin(rad)) * l + Math.abs(Math.cos(rad)) * taille;
			const marge = (c.type === 'rue' ? 14 : 3) * u; // des noms de rues espacés : jamais en grappe
			const b = [c.x - w / 2 - marge, c.y - h / 2 - marge, c.x + w / 2 + marge, c.y + h / 2 + marge];
			if (prises.some((p) => !(b[2] < p[0] || b[0] > p[2] || b[3] < p[1] || b[1] > p[3]))) continue;
			// Une même rue, une même rivière : un nom par écran suffit. Un numéro de route revient le long de l'axe, mais
			// jamais à moins de 260 pixels du précédent : un repère, pas un chapelet.
			if (c.type !== 'route' && vus.has(c.n)) continue;
			if (c.type === 'route' && (poses.get(c.n) ?? []).some(([x, y]) => Math.hypot(x - c.x, y - c.y) < 260 * u)) continue;
			vus.add(c.n);
			if (c.type === 'route') poses.set(c.n, [...(poses.get(c.n) ?? []), [c.x, c.y]]);
			prises.push(b);
			sortie.push({ ...c, taille, l });
			if (sortie.length >= 48) break;
		}
		return sortie;
	});

	// ---------------------------------------------------------------- cercles (couches d'effectifs)
	const cercles = $derived.by(() => {
		if (enCompetence || !donnees || vueCouche?.mode !== 'symboles' || !fond) return [];
		const max = (parEpci ? donnees.epci?.maximum : donnees.maximum) || 1;
		const rayon = 30 / pxPalier;
		const liste = parEpci
			? [...centresEpci].map(([e, p]) => ({ c: e, x: p.x, y: p.y, v: donnees.epci.valeurs[e]?.v }))
			: fond.communes.map((c) => ({ c: c.c, x: c.x, y: c.y, v: donnees.valeurs[c.c]?.v }));
		return liste
			.filter((x) => x.v > 0 && x.x >= champ[0] && x.x <= champ[2] && x.y >= champ[1] && x.y <= champ[3])
			.map((x) => ({ ...x, r: rayon * Math.sqrt(x.v / max) }))
			.sort((a, b) => b.r - a.r);
	});

	// ---------------------------------------------------------------- lieux clés
	const colonnes = $derived(Object.fromEntries((lieux?.colonnes ?? []).map((k, i) => [k, i])));
	const tousLieux = $derived(
		(lieux?.lieux ?? []).map((l) => ({
			id: l[colonnes.id],
			n: l[colonnes.n],
			type: l[colonnes.type],
			p: l[colonnes.p],
			s: l[colonnes.s],
			c: l[colonnes.c],
			x: l[colonnes.x],
			y: l[colonnes.y],
			maj: l[colonnes.maj],
			rang: priorite(l[colonnes.p], l[colonnes.type])
		}))
	);
	const toit = (p) => (p === 2 || p === 1 ? 'classe' : p === 0 ? 'inscrit' : p === -2 ? 'musee' : 'autre');
	const lienNotice = (l) => `https://pop.culture.gouv.fr/notice/${l.id.startsWith('PA') ? 'merimee' : 'museo'}/${l.id}`;
	const libelleLieu = (l) => [lieux?.types?.[l.type], lieux?.protections?.[String(l.p)], l.s].filter(Boolean).join(' · ');

	// ---------------------------------------------------------------- lieux du thème (demande de T du 18 novembre)
	// Chaque grand thème pose ses propres lieux : organismes publics (annuaire de l'administration), gares (horaires
	// publiés), établissements employeurs (répertoire SIRENE), monuments (patrimoine). Registre contenus/acteurs-carte.yaml,
	// proposition à valider : un type entre dans un thème quand sa mission répond à la question du thème. Trois codes
	// visuels, une question chacun : la forme dit ce qu'est le lieu, la couleur du toit qui est derrière, le socle jusqu'où
	// il agit. Aucun classement (RG20) : listes alphabétiques ; la taille d'une maquette ne dit rien.
	let R = $state(memoire.acteursCarte);
	let employeurs = $state({ ...memoire.employeurs });
	let details = $state({ ...memoire.details });
	let masquees = $state({}); // familles cachées sur la carte par le visiteur
	let montres = $state({}); // éléments montrés par famille dans la liste du panneau
	const MONTRES = 12;
	const theme = $derived(mode.id);
	const colA = $derived(Object.fromEntries((R?.colonnes ?? []).map((k, i) => [k, i])));
	const organismes = $derived(
		(R?.lieux ?? []).flatMap((l) => {
			const k = l[colA.k];
			const ty = R.types[k];
			if (!ty) return [];
			return [{ kind: k === 'gare' ? 'gare' : 'organisme', id: l[colA.id], n: l[colA.n], k, x: l[colA.x], y: l[colA.y], c: l[colA.c], servies: l[colA.r], famille: ty.famille, forme: ty.forme, ressort: ty.ressort, socle: R.ressorts[ty.ressort]?.socle ?? 0, themes: ty.themes }];
		})
	);
	// Employeurs de la question : le fichier de son thème, ou celui d'un autre (l'hébergement des personnes âgées est
	// rangé en cohésion) ; demandé à l'ouverture de la question, il arrive après le geste, déjà peint (H2).
	const themesEmployeurs = $derived([...new Set((specQuestion?.lieux ?? []).filter((g) => g.employeurs).map((g) => g.employeurs.theme))]);
	$effect(() => {
		for (const th of themesEmployeurs) {
			if (!R?.employeurs_themes?.includes(th) || untrack(() => employeurs[th])) continue;
			demander(`emp:${th}`, resolve('/cartes/employeurs/[theme].json', { theme: th })).then((x) => {
				if (!x) return;
				memoire.employeurs[th] = x;
				employeurs = { ...employeurs, [th]: x };
			});
		}
	});
	function lireEmployeurs(f) {
		const k = Object.fromEntries(f.colonnes.map((c, i) => [c, i]));
		return f.lieux.map((l) => ({ kind: 'employeur', id: l[k.id], n: l[k.n], x: l[k.x], y: l[k.y], c: l[k.c], famille: f.familles[l[k.fam]], t: l[k.t], a: l[k.a], e: l[k.e], th: l[k.th], forme: f.activites[l[k.a]]?.[1] ?? 'bureau', ressort: 'commune', socle: 0 }));
	}
	const employeursPar = $derived(Object.fromEntries(themesEmployeurs.filter((th) => employeurs[th]).map((th) => [th, lireEmployeurs(employeurs[th])])));
	const monuments = $derived(tousLieux.map((l) => ({ ...l, kind: 'monument', famille: 'patrimoine', socle: 0 })));
	// Lieux de la question, rangés par rôle (registre des questions) : un lieu n'est posé que s'il répond à la question.
	// Un lieu nommé par deux rôles va au premier.
	const roles = $derived.by(() => {
		const vus = new Set();
		return (specQuestion?.lieux ?? []).map((g, i) => {
			const items = [];
			if (g.organismes) items.push(...organismes.filter((o) => o.kind === 'organisme' && g.organismes.includes(o.k)));
			if (g.gares) items.push(...organismes.filter((o) => o.kind === 'gare'));
			if (g.monuments) items.push(...monuments);
			if (g.employeurs) {
				const e = g.employeurs;
				const min = e.tranche_min ? Number(e.tranche_min) : null;
				const max = e.tranche_max ? Number(e.tranche_max) : null;
				items.push(...(employeursPar[e.theme] ?? []).filter((p) => (!e.activites || e.activites.some((a) => p.a?.startsWith(a))) && (min === null || (p.t ?? 0) >= min) && (max === null || (p.t ?? 0) <= max)));
			}
			const propres = items.filter((p) => !vus.has(p.id) && vus.add(p.id)).map((p) => ({ ...p, role: i }));
			return { i, role: g.role, pourquoi: g.pourquoi, zones: g.zones ?? null, employeurs: g.employeurs ?? null, items: propres, charge: !g.employeurs || Boolean(employeursPar[g.employeurs.theme]) };
		});
	});
	const poisTheme = $derived(roles.flatMap((r) => r.items));
	// Un lieu choisi reste lisible même quand on change de thème : sa fenêtre ne se ferme pas d'elle-même.
	const poiParId = $derived(new Map([...poisTheme, ...(lieuChoisi ? [lieuChoisi] : [])].map((p) => [p.id, p])));
	// Ordre d'affichage quand deux lieux se disputent une case de l'écran (jamais un rang publié) : ceux qui agissent le
	// plus loin, puis les gares, les employeurs selon leur tranche d'effectif, les monuments selon leur protection.
	const rangDe = (p) => (p.kind === 'monument' ? p.rang : p.kind === 'employeur' ? 20 + (p.t ?? 0) / 2 : 60 + p.socle * 10 + (p.kind === 'gare' ? 5 : 0));
	// Trois paliers, comme les niveaux de la carte (seuils du registre des questions, proposition à valider) : de loin,
	// ce qui agit au-delà d'une commune, les monuments classés et les établissements d'au moins 250 salariés ; à l'échelle
	// des communes, tous les organismes et monuments, les établissements d'au moins 50 salariés ; à l'échelle des rues
	// (sous 30 m par pixel), ceux d'au moins 10 salariés. Tranches SIRENE, jamais devinées ; la liste les donne tous.
	const SEUIL_RUES = 30;
	const palier = $derived(niveau === 'epci' ? 'loin' : metresParPixel(vue) < SEUIL_RUES ? 'rues' : 'communes');
	const S = $derived(C.seuils ?? { loin: 32, communes: 21, rues: 11 });
	const SALARIES = { 11: 10, 12: 20, 21: 50, 22: 100, 31: 200, 32: 250, 41: 500, 42: 1000, 51: 2000, 52: 5000, 53: 10000 };
	const montrable = (p, pal) => {
		if (p.kind === 'employeur') return (p.t ?? 0) >= S[pal];
		if (p.kind === 'organisme') return pal !== 'loin' || p.socle > 0;
		if (p.kind === 'monument') return pal !== 'loin' || toit(p.p) === 'classe';
		return true;
	};
	const poisCarte = $derived(enCompetence ? [] : poisTheme.filter((p) => !masquees[p.role] && montrable(p, palier)));
	// Une place par case d'écran, à la plus haute priorité ; les autres ne sont pas dessinés (ni point ni compteur, qui
	// chargeaient la carte) : la légende dit combien attendent qu'on s'approche. Plusieurs lieux à la même adresse (la
	// mairie, l'intercommunalité, un service) sont écartés en couronne autour de leur point commun.
	const echelleIcone = $derived(Math.min(2.1, Math.max(1, 0.95 + 0.17 * Math.log2(Math.max(1, zoomPalier)))) / pxPalier);
	const affiches = $derived.by(() => {
		if (!lieuxCarte || !poisCarte.length || !largeurPx) return { icones: [], caches: 0, familles: new Set() };
		// Vu de loin (tout le département), des cases plus larges : quelques édifices repères. De près, la case suit la
		// taille des maquettes, qui grandissent avec le zoom : jamais deux édifices l'un sur l'autre.
		const cote = Math.max(zoomPalier < 1.6 ? 64 : zoomPalier < 3 ? 48 : 42, 36 * echelleIcone * pxPalier) / pxPalier;
		const groupes = new Map();
		for (const p of poisCarte) {
			if (!(p.x > champ[0] && p.x < champ[2] && p.y > champ[1] && p.y < champ[3])) continue;
			const k = `${p.x}:${p.y}`;
			if (!groupes.has(k)) groupes.set(k, []);
			groupes.get(k).push(p);
		}
		const r = 9 * echelleIcone;
		const visibles = [];
		for (const g of groupes.values()) {
			if (g.length === 1) {
				visibles.push(g[0]);
				continue;
			}
			g.sort((a, b) => rangDe(b) - rangDe(a) || a.id.localeCompare(b.id));
			g.forEach((p, i) => {
				const angle = Math.PI + (2 * Math.PI * i) / g.length;
				visibles.push({ ...p, x: p.x + r * Math.cos(angle), y: p.y + r * 0.62 * Math.sin(angle), ancre: [p.x, p.y] });
			});
		}
		const tri = visibles.sort((a, b) => rangDe(b) - rangDe(a) || a.id.localeCompare(b.id));
		const cases = new Set();
		const icones = [];
		for (const l of tri) {
			const cle = `${Math.floor(l.x / cote)}:${Math.floor(l.y / cote)}`;
			if (cases.has(cle) && l.id !== lieuChoisi?.id) continue;
			cases.add(cle);
			icones.push(l);
		}
		// Dessinés du fond vers l'avant : un édifice plus bas à l'écran passe devant.
		icones.sort((a, b) => a.y - b.y);
		return { icones, caches: tri.length - icones.length, familles: new Set(tri.map((p) => p.famille)) };
	});
	// Lieux de la question que le palier ne pose pas encore (employeurs plus petits) : comptés dans la légende.
	const enAttente = $derived(lieuxCarte ? poisTheme.filter((p) => !masquees[p.role] && !montrable(p, palier) && p.x > champ[0] && p.x < champ[2] && p.y > champ[1] && p.y < champ[3]).length : 0);
	// Lieux du territoire de la page, par famille, puis par commune et par nom (aucun classement).
	const dansTerritoire = (c) => (echelle === 'commune' ? c === t.code : echelle === 'epci' ? parCode.get(c)?.e === t.code : true);
	const nomFamille = (f) => (f === 'patrimoine' ? 'Patrimoine protégé et musées' : (R?.familles?.[f]?.nom ?? f));
	const ordreFamilles = $derived([...Object.keys(R?.familles ?? {}), 'patrimoine']);
	const tri = new Intl.Collator('fr');
	function grouper(liste) {
		const m = new Map();
		for (const p of liste) {
			if (!m.has(p.famille)) m.set(p.famille, []);
			m.get(p.famille).push(p);
		}
		return [...m]
			.sort((a, b) => ordreFamilles.indexOf(a[0]) - ordreFamilles.indexOf(b[0]))
			.map(([f, items]) => ({ id: f, nom: nomFamille(f), detail: R?.familles?.[f]?.detail ?? null, items: items.sort((a, b) => tri.compare(parCode.get(a.c)?.n ?? '', parCode.get(b.c)?.n ?? '') || tri.compare(a.n, b.n)) }));
	}
	// Zones de la question sur le territoire de la page : les carreaux qui le couvrent sont demandés avec la question
	// (pas pour le département : plus de trois cents carreaux ; ses zones se lisent sur la carte, en s'approchant).
	const clesTerritoire = $derived(echelle === 'departement' || !roleDeNature.size ? [] : clesDans(C.cadre));
	$effect(() => {
		const cles = clesTerritoire;
		untrack(() => chargerTuiles(cles));
	});
	const zonesIci = $derived(plan && roleDeNature.size ? clesTerritoire.filter((c) => tuiles[c]).flatMap((c) => zonesDe(c, tuiles[c])).filter((z) => z.c && dansTerritoire(z.c)) : []);
	const zonesPretes = $derived(clesTerritoire.every((c) => tuiles[c]));
	// Chaque rôle de la question et ce qu'il compte sur le territoire de la page : la colonne de gauche permet d'en
	// cacher un sur la carte, le panneau les liste.
	const rolesIci = $derived(
		roles.map((r) => {
			const itemsIci = r.items.filter((p) => dansTerritoire(p.c));
			const zones = r.zones ? zonesIci.filter((z) => z.role === r.i) : [];
			return { ...r, itemsIci, zonesIci: zones, ici: itemsIci.length + zones.length, pret: r.charge && (!r.zones || echelle === 'departement' || zonesPretes) };
		})
	);
	// Sources citées : celles des lieux que la question pose (annuaire, horaires des gares, SIRENE, BD TOPO).
	const sourcesTheme = $derived.by(() => {
		const g = specQuestion?.lieux ?? [];
		const ids = new Set();
		if (g.some((x) => x.organismes)) ids.add('S344');
		if (g.some((x) => x.gares)) ids.add(R?.types?.gare?.source ?? 'S355');
		if (g.some((x) => x.employeurs)) ids.add(R?.employeurs?.source ?? 'S347');
		const s = (R?.sources ?? []).filter((x) => ids.has(x.id));
		if (g.some((x) => x.zones) && plan) s.push({ id: plan.source, producteur: plan.producteur, nom: plan.nom });
		return s;
	});
	const patrimoineIci = $derived((specQuestion?.lieux ?? []).some((x) => x.monuments));
	// Employeurs d'un rôle groupés par tranche d'effectif, de la plus grande à la plus petite, puis par ordre alphabétique
	// (aucun territoire classé) ; les autres lieux par commune, puis par nom.
	function rangerRole(items) {
		if (!items.length || items[0].kind !== 'employeur') return [{ id: 'tous', titre: null, items: items.slice().sort((a, b) => tri.compare(parCode.get(a.c)?.n ?? '', parCode.get(b.c)?.n ?? '') || tri.compare(a.n, b.n)) }];
		const m = new Map();
		for (const p of items) {
			const k = p.t ?? 0;
			if (!m.has(k)) m.set(k, []);
			m.get(k).push(p);
		}
		return [...m]
			.sort((a, b) => b[0] - a[0])
			.map(([k, liste]) => ({ id: String(k), titre: R?.employeurs?.tranches?.[k] ?? libelleTranche(k), items: liste.sort((a, b) => tri.compare(a.n, b.n)) }));
	}
	// Les premiers lieux d'un rôle, groupes compris, jusqu'à `n` : la liste s'allonge à la demande.
	function couper(groupes, n) {
		let reste = n;
		const sortie = [];
		for (const g of groupes) {
			if (reste <= 0) break;
			sortie.push({ ...g, total: g.items.length, items: g.items.slice(0, reste) });
			reste -= g.items.length;
		}
		return sortie;
	}
	// Une zone se montre en s'en approchant : le plan la trace, avec son nom.
	function montrerZone(z) {
		const cote = Math.max(((Math.sqrt(z.ha * 10000) / (fond?.metres_par_unite ?? 70)) * 5), 24);
		voler({ x: z.x - cote / 2, y: z.y - cote / rapport / 2, l: cote, h: cote / rapport });
	}
	const BORNES = [[11, 10, 19], [12, 20, 49], [21, 50, 99], [22, 100, 199], [31, 200, 249], [32, 250, 499], [41, 500, 999], [42, 1000, 1999], [51, 2000, 4999], [52, 5000, 9999]];
	function libelleTranche(k) {
		if (k === 53) return '10 000 salariés et plus';
		const b = BORNES.find((x) => x[0] === k);
		return b ? `${nombre(b[1])} à ${nombre(b[2])} salariés` : 'Effectif non publié';
	}
	const famillesCarte = $derived([...(affiches.familles ?? [])].sort((a, b) => ordreFamilles.indexOf(a) - ordreFamilles.indexOf(b)));
	// Compétents ici, installés ailleurs : organismes du thème dont le ressort couvre le territoire de la page, d'après
	// les communes que l'annuaire leur rattache ou d'après leur ressort (intercommunalité, arrondissement, département).
	// Un ressort que l'annuaire ne publie pas n'est pas deviné : l'organisme n'est pas cité.
	const codesIci = $derived(echelle === 'commune' ? [t.code] : echelle === 'epci' ? (fond?.communes ?? []).filter((c) => c.e === t.code).map((c) => c.c) : []);
	function couvre(o) {
		if (o.servies) return o.servies.some((c) => codesIci.includes(c));
		const arr = R?.arrondissements?.communes ?? {};
		if (['departement', 'departements', 'region'].includes(o.ressort)) return true;
		if (o.ressort === 'arrondissement') return codesIci.some((c) => arr[c] && arr[c] === arr[o.c]);
		if (o.ressort === 'epci') return codesIci.some((c) => parCode.get(c)?.e === parCode.get(o.c)?.e);
		return false;
	}
	const typesQuestion = $derived(new Set((specQuestion?.lieux ?? []).flatMap((g) => g.organismes ?? [])));
	const ailleurs = $derived(volet === 'lieux' && echelle !== 'departement' && fond ? grouper(organismes.filter((o) => o.kind === 'organisme' && typesQuestion.has(o.k) && !dansTerritoire(o.c) && couvre(o))) : []);

	// ---------------------------------------------------------------- acteurs du thème (fenêtre « Acteurs »)
	// Demande de T du 20 novembre (suite) : la fenêtre lit le thème étudié (et, au choix, une de ses questions), pas une
	// politique seule. Ses acteurs viennent des chaînes des politiques de ses questions, des organismes de l'annuaire
	// rattachés au thème, des établissements employeurs de son fichier, des médias et des représentants d'intérêts
	// (src/lib/acteurs-theme.js). Fenêtre fermée, le thème et la question sont ceux de la carte (porte d'entrée).
	let themeFenetre = $state(null);
	let questionFenetre = $state(null);
	const themeActeurs = $derived(fenetre && themeFenetre ? themeFenetre : modeId);
	const questionActeurs = $derived(fenetre ? questionFenetre : enCompetence ? null : (question?.id ?? null));
	const dimActeurs = $derived(C.dimensions.find((m) => m.id === themeActeurs) ?? mode);
	const specsActeurs = $derived(registreQuestions?.themes?.[dimActeurs.id] ?? []);
	const choisiesActeurs = $derived(questionActeurs ? specsActeurs.filter((q) => q.id === questionActeurs) : specsActeurs);
	const polsActeurs = $derived([...new Set(choisiesActeurs.flatMap((q) => q.politiques ?? []))]);
	const regActeurs = $derived(registreQuestions?.acteurs ?? null);
	const acteursOuverts = $derived(Boolean(fenetre) || volet === 'acteurs');
	// Le fichier des employeurs du thème et celui de l'économie (les médias en sont), demandés à l'ouverture des acteurs.
	$effect(() => {
		if (!acteursOuverts || !R) return;
		for (const th of [dimActeurs.id, 'economie']) {
			if (!R.employeurs_themes?.includes(th) || untrack(() => employeurs[th])) continue;
			demander(`emp:${th}`, resolve('/cartes/employeurs/[theme].json', { theme: th })).then((x) => {
				if (!x) return;
				memoire.employeurs[th] = x;
				employeurs = { ...employeurs, [th]: x };
			});
		}
	});
	const lusActeurs = $derived(
		acteursOuverts ? Object.fromEntries([...new Set([dimActeurs.id, 'economie'])].filter((th) => employeurs[th]).map((th) => [th, lireEmployeurs(employeurs[th])])) : {}
	);
	// Centre du territoire : parmi plusieurs sites d'un même type d'organisme compétents ici, le plus proche est cité.
	const centreIci = $derived.by(() => {
		const b = unir(codesIci.map((c) => boites.get(c)));
		return b ? [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2] : null;
	});
	const organismesActeurs = $derived.by(() => {
		if (!acteursOuverts) return [];
		const types = questionActeurs
			? new Set([...choisiesActeurs.flatMap((q) => (q.lieux ?? []).flatMap((g) => g.organismes ?? [])), ...(regActeurs?.cles?.[dimActeurs.id] ?? [])])
			: null;
		const liste = organismes.filter((o) => o.kind === 'organisme' && (types ? types.has(o.k) : o.themes?.includes(dimActeurs.id))).map((o) => ({ ...o, ici: dansTerritoire(o.c) }));
		const ici = liste.filter((o) => o.ici);
		if (echelle === 'departement') return ici;
		const typesIci = new Set(ici.map((o) => o.k));
		const loin = new Map();
		const d2 = (o) => (centreIci ? (o.x - centreIci[0]) ** 2 + (o.y - centreIci[1]) ** 2 : 0);
		for (const o of liste) {
			if (o.ici || typesIci.has(o.k) || !couvre(o)) continue;
			const avant = loin.get(o.k);
			if (!avant || d2(o) < d2(avant)) loin.set(o.k, o);
		}
		return [...ici, ...loin.values()];
	});
	// Établissements employeurs du thème sur le territoire : ceux que ses questions posent sur la carte, à partir d'une
	// tranche qui grandit avec le territoire (10 salariés pour une commune, 50 pour une intercommunalité, 250 pour le
	// département), rangés par tranche puis par nom. Seuils proposés, à valider par T.
	const SEUIL_ACTEURS = { commune: 11, epci: 21, departement: 32 };
	const employeursActeurs = $derived.by(() => {
		const th = dimActeurs.id;
		if (!R?.employeurs_themes?.includes(th)) return [];
		if (!lusActeurs[th]) return null;
		const crit = choisiesActeurs.flatMap((q) => (q.lieux ?? []).map((g) => g.employeurs).filter((e) => e && (e.theme ?? th) === th));
		const seuil = SEUIL_ACTEURS[echelle] ?? 11;
		const ok = (e, p) => (!e.activites || e.activites.some((a) => p.a?.startsWith(a))) && (!e.tranche_min || (p.t ?? 0) >= Number(e.tranche_min)) && (!e.tranche_max || (p.t ?? 0) <= Number(e.tranche_max));
		return lusActeurs[th]
			.filter((p) => dansTerritoire(p.c) && (p.t ?? 0) >= seuil && (!crit.length || crit.some((e) => ok(e, p))))
			.sort((a, b) => (b.t ?? -1) - (a.t ?? -1) || tri.compare(a.n, b.n));
	});
	// Médias : presse, radio et télévision du territoire, et ceux d'au moins dix salariés ailleurs dans le département.
	const mediasActeurs = $derived.by(() => {
		const reg = regActeurs?.medias;
		if (!reg) return [];
		if (!lusActeurs.economie) return null;
		const min = Number(reg.tranche_min_ailleurs ?? 11);
		return lusActeurs.economie
			.filter((p) => reg.activites.includes(p.a))
			.map((p) => ({ ...p, ici: dansTerritoire(p.c) }))
			.filter((p) => p.ici || (p.t ?? 0) >= min);
	});
	const nuancesElus = $derived(
		new Map((d.acteurs ?? []).flatMap((v) => v.lignes ?? []).flatMap((l) => l.personnes ?? []).filter((x) => x.couleur || x.nuance).map((x) => [clePersonne(x.nom), { couleur: x.couleur ?? null, nuance: x.nuance ?? null }]))
	);
	const tableauActeurs = $derived(
		acteursOuverts && chaines?.reseau && communActeurs
			? tableauTheme({
					x: chaines,
					commun: communActeurs,
					theme: dimActeurs.id,
					politiques: polsActeurs,
					registre: regActeurs ?? {},
					organismes: organismesActeurs,
					types: R?.types ?? {},
					employeurs: employeursActeurs,
					medias: mediasActeurs,
					activites: { ...(employeurs.economie?.activites ?? {}), ...(employeurs[dimActeurs.id]?.activites ?? {}) },
					nomCommune: (c) => parCode.get(c)?.n ?? null,
					nuances: nuancesElus
				})
			: null
	);
	const themesActeurs = $derived(
		C.dimensions.map((m) => ({ id: m.id, nom: m.nom, questions: (registreQuestions?.themes?.[m.id] ?? []).map((q) => ({ id: q.id, nom: q.nom, politiques: q.politiques ?? [] })) }))
	);

	// ---------------------------------------------------------------- fenêtre d'un lieu
	const cleDetail = (p) => {
		if (p.kind !== 'employeur') return p.c;
		const n = Object.values(employeurs).find(Boolean)?.paquets?.[p.c] ?? 1;
		return n > 1 ? `${p.c}-${Number(p.id) % n}` : p.c;
	};
	async function chargerDetail(p) {
		const cle = cleDetail(p);
		if (details[cle]) return;
		const x = await demander(`d:${cle}`, resolve('/cartes/acteurs/[cle].json', { cle }));
		if (x) {
			memoire.details[cle] = x;
			details = { ...details, [cle]: x };
		}
	}
	const fiche = $derived(lieuChoisi && lieuChoisi.kind !== 'monument' ? (details[cleDetail(lieuChoisi)]?.[lieuChoisi.kind === 'employeur' ? 'employeurs' : 'organismes']?.[lieuChoisi.id] ?? null) : null);
	const typeDe = (p) => (p.kind === 'employeur' ? null : p.kind === 'monument' ? null : R?.types?.[p.k]);
	const missionDe = (p) => (p.kind === 'employeur' ? R?.employeurs?.mission : p.kind === 'monument' ? null : typeDe(p)?.mission);
	const themesDe = (p) => (p.kind === 'employeur' ? [...(R?.employeurs?.themes ?? []), ...(p.th ?? [])] : p.kind === 'monument' ? (R?.patrimoine?.themes ?? []) : (typeDe(p)?.themes ?? []));
	const sousTitre = (l) => (l.kind === 'monument' ? libelleLieu(l) : l.kind === 'employeur' ? (activiteDe(l) ?? R?.formes?.[l.forme]) : R?.formes?.[l.forme]);
	const sourceDe = (p) => (R?.sources ?? []).find((s) => s.id === (p.kind === 'employeur' ? 'S347' : p.kind === 'gare' ? 'S355' : 'S344'));
	const activiteDe = (p) => (p.a ? (Object.values(employeurs).find((f) => f?.activites?.[p.a])?.activites[p.a][0] ?? null) : null);
	const date = (iso) => (iso ? iso.slice(0, 10).split('-').reverse().join('/') : null);
	const metres = $derived(fond?.metres_par_unite ?? 70);
	const distanceKm = (a, b) => (Math.hypot(a.x - b.x, a.y - b.y) * metres) / 1000;
	// Du même type, au plus près : trois lieux de même nature (même type d'organisme, même activité d'employeur).
	const voisins = $derived.by(() => {
		const p = lieuChoisi;
		if (!p || p.kind === 'monument') return [];
		const pareils = p.kind === 'employeur' ? Object.values(employeursPar).flat().filter((x) => x.a === p.a) : organismes.filter((x) => x.k === p.k);
		return pareils
			.filter((x) => x.id !== p.id)
			.map((x) => ({ p: x, km: distanceKm(p, x) }))
			.sort((a, b) => a.km - b.km || a.p.id.localeCompare(b.p.id))
			.slice(0, 3);
	});
	// Périmètre d'action : les communes que l'annuaire rattache au service, ou son ressort ; rien de deviné.
	function perimetreDe(p, f) {
		const per = f?.perimetre;
		if (!per) return null;
		const toutes = (fond?.communes ?? []).map((c) => c.c);
		const codes = per.codes ?? (per.epci ? (fond?.communes ?? []).filter((c) => c.e === per.epci).map((c) => c.c) : per.departement ? toutes : null);
		if (!codes) return { texte: "L'annuaire de l'administration ne publie pas les communes de son ressort.", codes: null };
		const arr = R?.arrondissements;
		const nomArr = p.ressort === 'arrondissement' && arr ? arr.noms[arr.communes[p.c]] : null;
		const texte =
			per.origine === 'annuaire'
				? `${codes.length} communes, que l'annuaire de l'administration rattache à ce service.`
				: p.ressort === 'commune'
					? `La commune de ${parCode.get(p.c)?.n ?? ''}.`
					: p.ressort === 'epci'
						? `Les ${codes.length} communes de ${nomEpci.get(per.epci)?.n ?? "l'intercommunalité"}.`
						: nomArr
							? `Les ${codes.length} communes de l'arrondissement de ${nomArr}.`
							: p.ressort === 'region' || p.ressort === 'departements'
								? `${p.ressort === 'region' ? 'La région' : 'Plusieurs départements'}, dont les ${codes.length} communes du département.`
								: `Les ${codes.length} communes du département.`;
		return { texte, codes };
	}
	const perimetreChoisi = $derived(lieuChoisi && fiche ? perimetreDe(lieuChoisi, fiche) : null);
	// Le thème autour du lieu : les premières couches du thème, pour sa commune, son intercommunalité et le département.
	const couchesFenetre = $derived(mode.couches.filter((c) => c.mode === 'aplats').slice(0, 3));
	$effect(() => {
		if (!lieuChoisi || volet !== 'lieux') return;
		for (const c of couchesFenetre) untrack(() => chargerCouche(c.slug));
	});
	// Ce que montre le panneau se voit sur la carte : les quartiers entrent dans le cadre.
	const cadreDe = (codes) => {
		const b = unir([C.cadre, ...codes.map((c) => parCode.get(c)).filter(Boolean).map((c) => boite(c.d))]);
		return cadrer(b, rapport, C, 0.08);
	};
	function ouvrirOnglet(id) {
		onglet = id;
	}
	// Un repère de l'identité se montre sur la carte : son mode de lecture et sa couche.
	function montrerCouche(slug) {
		const m = C.dimensions.find((x) => x.couches.some((c) => c.slug === slug));
		if (!m) return;
		modeId = m.id;
		coucheSlug = slug;
		ouverte = null;
		ecrireAdresse();
	}
	function basculerQuartiers(oui) {
		voirQuartiers = oui;
		if (oui) voler(cadreDe([]));
	}
	function choisirLieu(l, centrer = true) {
		lieuChoisi = l;
		if (l.kind === 'monument' && !photos) demander('photos', resolve('/cartes/photos-lieux.json')).then((x) => (photos = memoire.photos = x));
		if (l.kind !== 'monument') chargerDetail(l);
		perimetre = null;
		onglet = 'lieux';
		panneau?.scrollTo?.({ top: 0 });
		if (centrer) {
			const l2 = Math.min(vue.l, 260);
			voler({ x: l.x - l2 / 2, y: l.y - l2 / rapport / 2, l: l2, h: l2 / rapport }, 600);
		}
	}

	// ---------------------------------------------------------------- couches : définitions à la demande
	let ouverte = $state(null);
	const definitionDe = (c) => {
		if (!definitions) return null;
		const f = c.fiche ? definitions.fiches[c.fiche] : null;
		return { texte: f?.definition ?? definitions.couches[c.slug]?.methode?.[0] ?? null, calcul: f?.calcul ?? null, methode: definitions.couches[c.slug]?.methode ?? [] };
	};

	// ---------------------------------------------------------------- qui décide : initiales, jamais de photo
	const PERSONNES = new Set(['executif_communal', 'executif_intercommunal', 'conseillers_departementaux', 'parlementaires']);
	function personnes(texte) {
		const [noms, depuis] = texte.split(/, depuis le /);
		return noms.split(', ').map((n) => {
			const mots = n.trim().split(/\s+/);
			const famille = mots.filter((m) => m === m.toUpperCase() && /\p{L}/u.test(m));
			const prenom = mots.find((m) => m !== m.toUpperCase()) ?? mots[0];
			return { nom: n.trim(), initiales: `${prenom?.[0] ?? ''}${famille[0]?.[0] ?? mots[mots.length - 1]?.[0] ?? ''}`.toUpperCase(), depuis: depuis ?? null };
		});
	}

	// ---------------------------------------------------------------- légende et repères
	const metresBarre = $derived.by(() => {
		const m = (fond?.metres_par_unite ?? 70) * (110 / pxParUnite);
		const pas = [500, 1000, 2000, 5000, 10000, 20000, 50000];
		const v = pas.reduce((a, b) => (Math.abs(b - m) < Math.abs(a - m) ? b : a), pas[0]);
		return { px: (v / (fond?.metres_par_unite ?? 70)) * pxParUnite, texte: v >= 1000 ? `${v / 1000} km` : `${v} m` };
	});
	// Noms du niveau affiché, là où ils tiennent dans leur territoire, sans chevauchement : le territoire de la page et
	// son intercommunalité d'abord, puis les plus étendus (un ordre d'écriture, pas un rang publié).
	const boitesEpci = $derived.by(() => {
		const m = new Map();
		for (const c of fond?.communes ?? []) m.set(c.e, unir([m.get(c.e), boites.get(c.c)]));
		return m;
	});
	const etiquettes = $derived.by(() => {
		if (!fond || !largeurPx) return [];
		const taille = 12 / pxPalier;
		const aire = (b) => (b[2] - b[0]) * (b[3] - b[1]);
		const lettre = niveau === 'epci' ? 0.7 : 0.56;
		const candidats =
			niveau === 'epci'
				? (fond.intercommunalites ?? []).map((e) => ({ c: e.c, n: court(e.n), b: boitesEpci.get(e.c), ...centresEpci.get(e.c), principale: e.c === parente, epci: true }))
				: communesVues.map((c) => ({ c: c.c, n: c.n, b: boites.get(c.c), x: c.x, y: c.y, principale: echelle === 'commune' && c.c === t.code, famille: c.e === parente }));
		const tri = candidats
			.filter((x) => x.b && x.x !== undefined && dansChamp(x.b))
			.sort((a, b) => b.principale - a.principale || Boolean(b.famille) - Boolean(a.famille) || aire(b.b) - aire(a.b));
		const prises = [];
		const sortie = [];
		for (const x of tri) {
			const h = x.principale ? taille * 1.2 : taille;
			const l = x.n.length * h * lettre;
			if (!x.principale && l > (x.b[2] - x.b[0]) * 1.1) continue; // un nom plus large que son territoire n'est pas écrit
			const be = [x.x - l / 2, x.y - h, x.x + l / 2, x.y + h * 0.4];
			if (prises.some((b) => !(be[2] < b[0] || be[0] > b[2] || be[3] < b[1] || be[1] > b[3]))) continue;
			prises.push(be);
			sortie.push({ c: x.c, n: x.n, x: x.x, y: x.y, taille: h, principale: x.principale, epci: Boolean(x.epci) });
			if (sortie.length >= 90) break;
		}
		return sortie;
	});
	// Fil du rattachement sur la carte : département, intercommunalité, commune ; chaque étage mène à sa page.
	const filCarte = $derived(
		(t.fil ?? [])
			.filter((f) => ['departement', 'epci', 'commune'].includes(f.niveau))
			.map((f) => ({ ...f, nom: f.niveau === 'epci' ? court(f.nom) : f.nom, courant: f.niveau === echelle }))
	);
	const vb = $derived(`${vue.x.toFixed(1)} ${vue.y.toFixed(1)} ${vue.l.toFixed(1)} ${vue.h.toFixed(1)}`);
	const coucheQuartiers = $derived(quartiers?.couches?.[0] ?? null);
	let quartierCouche = $state(0);
	const qc = $derived(quartiers?.couches?.[quartierCouche] ?? coucheQuartiers);
	// Communes soulignées sur la carte : le périmètre d'un acteur montré depuis l'onglet « Acteurs ».
	const soulignes = $derived(new Set(perimetre ? perimetre.codes : []));
	// Trois onglets, tous tenus par la question choisie (demande de T du 19 novembre) : ce qu'il faut en retenir, qui agit,
	// où sont les lieux.
	const ONGLETS = $derived(
		[
			{ id: 'essentiel', nom: "L'essentiel" },
			{ id: 'acteurs', nom: 'Acteurs', si: d.acteurs.length > 0 || Boolean(d.politiques) },
			{ id: 'lieux', nom: 'Lieux', si: roles.length > 0 || Boolean(d.patrimoine) }
		].filter((o) => o.si !== false)
	);
	// Constat ouvert sur sa définition (le « ? » de chaque constat).
	const definitionDeSlug = (slug) => {
		const c = mode.couches.find((x) => x.slug === slug);
		return c ? definitionDe(c) : null;
	};
	// Familles de nuances présentes parmi les élus : la légende des couleurs ne montre que celles-là.
	const famillesVues = $derived.by(() => {
		const m = new Map();
		for (const v of d.acteurs) {
			for (const x of [v.majorite, ...v.lignes.flatMap((l) => l.personnes ?? [])]) if (x?.famille && x.couleur) m.set(x.famille, { libelle: x.famille_libelle, couleur: x.couleur });
		}
		return [...m.values()];
	});
	const ETATS_COURTS = ETATS;
	// Provenance d'une source citée par son producteur : statistique publique, registre, déclaration… (marque typographique).
	const fam = (producteur) => familleDe(d.provenances, producteur);
	const nombre = (n) => formaterNombre(n, 0);
</script>

<svelte:window onkeydown={clavier} />
{#if fenetre && chaines?.reseau && communActeurs}
	<FenetreActeurs
		x={chaines}
		commun={communActeurs}
		{t}
		{echelle}
		elus={d.acteurs}
		population={populationIci}
		politique={polActeurs}
		politiquesQuestion={enCompetence ? [politiqueId] : (question?.politiques ?? [])}
		themes={themesActeurs}
		bind:theme={themeFenetre}
		bind:question={questionFenetre}
		tableau={tableauActeurs}
		chargement={employeursActeurs === null || mediasActeurs === null}
		vignette={maquette}
		vue={fenetre.vue}
		contexte={enCompetence ? (polComp?.titre ?? '') : (question?.nom ?? '')}
		lien={lienGarde}
		montrer={montrerPerimetre}
		fermer={() => (fenetre = null)}
	/>
{/if}

<!-- Maquette d'un lieu : monument (toit selon la protection) ou acteur (toit selon la famille, socle selon le ressort). -->
{#snippet maquette(p, largeur, hauteur)}
	{#if p.kind === 'monument'}
		<svg viewBox="-16 -26 32 30" width={largeur} height={hauteur} aria-hidden="true" class="salle__mini toit-{toit(p.p)}"><use href="#iso-{p.type}" /></svg>
	{:else}
		<svg viewBox="-19 -27 38 38" width={largeur} height={hauteur} aria-hidden="true" class="salle__mini acteur fam-{p.famille}">
			{#if p.socle}<use class="salle__socle" href="#socle-{p.socle}" />{/if}
			<use href="#act-{p.forme}" transform={p.socle ? `translate(0 ${(-p.socle * MARCHE).toFixed(1)})` : undefined} />
		</svg>
	{/if}
{/snippet}
<!-- Petite courbe d'une série dans « Dans le temps » : la forme de l'évolution, sans axe ; les valeurs sont dans la
     phrase à côté (lecteur d'écran compris). Échelle propre à chaque série, de son minimum à son maximum. -->
{#snippet etincelle(points)}
	{@const vs = points.map((p) => p[1])}
	{@const bas = Math.min(...vs)}
	{@const haut = Math.max(...vs)}
	{@const xy = points.map((p, i) => [(i / (points.length - 1)) * 96 + 2, 26 - (haut > bas ? ((p[1] - bas) / (haut - bas)) * 22 : 11)])}
	<svg class="essentiel__etincelle" viewBox="0 0 100 30" width="100" height="30" aria-hidden="true">
		<polyline points={xy.map((p) => p.map((x) => x.toFixed(1)).join(',')).join(' ')} />
		<circle cx={xy[0][0]} cy={xy[0][1]} r="2" class="debut" />
		<circle cx={xy[xy.length - 1][0]} cy={xy[xy.length - 1][1]} r="2.6" />
	</svg>
{/snippet}
{#snippet puceRole(r)}
	{@const f = r.items[0]?.famille}
	{#if !r.items.length && r.zones}<i class="salle__puce salle__puce--zone" aria-hidden="true"></i>
	{:else if f === 'patrimoine'}<i class="salle__puce toit-classe" aria-hidden="true"></i>
	{:else}<i class="salle__puce fam-{f ?? 'aucune'}" aria-hidden="true"></i>{/if}
{/snippet}
{#snippet socleGlyphe(n)}
	<svg class="salle__glyphe-socle" viewBox="-10 -6 20 12" width="30" height="18" aria-hidden="true">{#if n}<g transform="scale(0.55)"><use class="salle__socle" href="#socle-{n}" /></g>{:else}<ellipse cx="0" cy="1" rx="4" ry="2" class="salle__socle-vide" />{/if}</svg>
{/snippet}
{#snippet lienCommune(code)}
	{@const c = parCode.get(code)}
	{@const ep = c?.e ? nomEpci.get(c.e) : null}
	{#if c}<a href={lienGarde('commune', c.s)}>{c.n}</a>{#if ep} · <a href={lienGarde('epci', ep.s)}>{court(ep.n)}</a>{/if}{/if}
{/snippet}

<section class="salle" class:avec-bandeau={jauges.length} aria-label="Carte et lecture de {t.nom}" bind:this={salle}>
	{#if jauges.length}
		<div class="salle__bandeau" role="group" aria-label="Situation de {t.nom}, une mesure clé par thème (touches 1 à {C.dimensions.length})">
			{#each jauges as j, i (j.dimension)}
				<button
					type="button"
					class="jauge"
					aria-pressed={j.dimension === modeId}
					aria-describedby={bulle?.j === j.dimension ? 'salle-bulle' : undefined}
					onclick={(ev) => cliquerJauge(j, ev.currentTarget)}
					onpointerenter={(ev) => survolerJauge(j, ev.currentTarget, ev)}
					onpointerleave={quitterJauge}
					onfocus={(ev) => survolerJauge(j, ev.currentTarget)}
					onblur={quitterJauge}
				>
					<span class="jauge__theme"><kbd aria-hidden="true">{i + 1}</kbd>{j.nom}</span>
					{#if j.id}
						<span class="jauge__valeur" class:absente={!j.texte}>{#if j.nombre}<b>{j.nombre}</b>{#if j.unite}{' '}<small>{j.unite}</small>{/if}{:else}Pas de valeur publiée ici{/if}</span>
						{#if j.bande}
							{@const b = bandeDe(j.bande)}
							<svg class="jauge__bande" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"
								><rect class="fond" x="0" y="3.5" width="100" height="1" /><rect class="moitie" x={b.q1} y="1.5" width={b.q3 - b.q1} height="5" /><rect class="mediane" x={b.med - 0.4} y="1" width="0.8" height="6" /><rect class="ici" x={b.v - 1.2} y="0" width="2.4" height="8" /></svg
							>
						{:else if j.reperes.length}
							<span class="jauge__repere">{j.reperes[0].nom} : {j.reperes[0].texte}</span>
						{/if}
						<span class="jauge__libelle">{#if j.position}<i aria-hidden="true">{SIGNE_POSITION[j.position]}</i> {/if}{j.libelle}</span>
						{#if j.positionTexte}<span class="sr-only">, {j.positionTexte}</span>{/if}
					{/if}
				</button>
			{/each}
		</div>
		{#if jaugeBulle}
			{@const j = jaugeBulle}
			<div
				class="salle__bulle"
				class:epinglee={bulle.epinglee}
				id="salle-bulle"
				role={bulle.epinglee ? 'dialog' : 'tooltip'}
				aria-label="Explication : {j.libelle}"
				style:left="{bulle.x}px"
				style:top="{bulle.y}px"
				style:width="min({LARGEUR_BULLE}px, 100% - 16px)"
				onpointerenter={garderBulle}
				onpointerleave={quitterJauge}
				onscroll={() => (sousBulle = null)}
			>
				<div class="bulle__tete">
					<p class="bulle__theme">{j.nom}</p>
					<button type="button" class="bulle__epingle" aria-pressed={bulle.epinglee} title={bulle.epinglee ? 'Détacher : la bulle se ferme quand on la quitte' : 'Épingler : la bulle reste ouverte'} onclick={() => (bulle = { ...bulle, epinglee: !bulle.epinglee })}>{bulle.epinglee ? 'Épinglée' : 'Épingler'}</button>
					<button type="button" class="bulle__fermer" aria-label="Fermer l'explication" onclick={fermerBulle}>×</button>
				</div>
				<p class="bulle__titre">{j.libelle}{#if j.periode}{' '}<span>· {j.periode}</span>{/if}</p>
				<p class="bulle__phrase">{j.phrase ?? j.etat}</p>
				{#if j.definition}<p class="bulle__k">Ce que c'est</p><p>{j.definition}</p>{/if}
				{#if j.calcul.length}
					<p class="bulle__k">Comment c'est calculé</p>
					<ul>{#each j.calcul as l, k (k)}<li>{l}</li>{/each}</ul>
				{/if}
				{#if j.positionTexte}
					<p class="bulle__k">Où se situe {t.nom}</p>
					<p>
						{t.nom} se situe {j.positionTexte.replace(/ communes semblables$/, '')}
						<button type="button" class="bulle__terme" aria-expanded={sousBulle?.type === 'groupe'} onpointerenter={(ev) => ouvrirSousBulle('groupe', ev.currentTarget, ev)} onfocus={(ev) => ouvrirSousBulle('groupe', ev.currentTarget)} onclick={(ev) => ouvrirSousBulle('groupe', ev.currentTarget, ev, true)}>communes semblables</button>.
					</p>
				{/if}
				{#if j.reperes.length}<p class="bulle__k">Repères</p><p>{j.reperes.map((r) => `${r.nom} : ${r.texte}`).join(' · ')}</p>{/if}
				{#if j.source}
					<p class="bulle__k">Source</p>
					<p>
						<button type="button" class="bulle__terme" aria-expanded={sousBulle?.type === 'source'} onpointerenter={(ev) => ouvrirSousBulle('source', ev.currentTarget, ev)} onfocus={(ev) => ouvrirSousBulle('source', ev.currentTarget)} onclick={(ev) => ouvrirSousBulle('source', ev.currentTarget, ev, true)}>{j.source.producteur}</button
						>{#if j.fiabilite}{' '}<span>· fiabilité : {j.fiabilite.toLocaleLowerCase('fr')}</span>{/if}
					</p>
				{/if}
				{#if j.fiche}<a class="bulle__lien" href={lienIndicateur(j.fiche)}>Tout sur cette mesure</a>{/if}
			</div>
			{#if sousBulle && ((sousBulle.type === 'groupe' && j.groupe) || (sousBulle.type === 'source' && j.source))}
				<div class="salle__bulle salle__bulle--sous" role="tooltip" style:left="{sousBulle.x}px" style:top="{sousBulle.y}px" onpointerenter={garderBulle} onpointerleave={quitterJauge}>
					{#if sousBulle.type === 'groupe'}
						<p class="bulle__k">Communes semblables</p>
						<p>{j.groupe.nom} : {nombre(j.groupe.taille)} communes.</p>
						<p>{j.groupe.chiffres}.</p>
						{#if t.type === 'commune'}<a class="bulle__lien" href={lienComparaison(t.slug)}>Comparer avec ces communes</a>{/if}
					{:else}
						<p class="bulle__k">Source</p>
						<p>{j.source.nom}</p>
						<p>{j.source.producteur}{#if j.source.licence} · {j.source.licence}{/if}</p>
						<a class="bulle__lien" href={lienSource(j.source.id)}>La source et sa vérification</a>
					{/if}
				</div>
			{/if}
		{/if}
	{/if}
	<nav class="salle__modes" class:salle__modes--bandeau={jauges.length} aria-label="Modes de lecture de la carte (touches 1 à {C.dimensions.length})">
		<div class="salle__lectures" role="group" aria-label="Lecture de la carte (touche C)">
			<button type="button" aria-pressed={!enCompetence} onclick={() => changerLecture('question')}><span class="salle__long">Questions du thème</span><span class="salle__court">Questions</span></button>
			<button type="button" aria-pressed={enCompetence} onclick={() => changerLecture('competence')}><span class="salle__long">Qui tient la compétence</span><span class="salle__court">Compétences</span></button>
		</div>
		{#if enCompetence}
			<p class="salle__rubrique">Politique publique</p>
			{#if competences}
				<ul class="salle__politiques" aria-label="Politiques publiques">
					{#each competences.politiques as p (p.id)}
						<li>
							<button type="button" class="salle__question-bouton" aria-pressed={p.id === politiqueId} onclick={() => changerPolitique(p.id)}>
								{p.titre}{#if politiquesTheme.includes(p.id)}<i class="salle__du-theme" title="Liée au thème {mode.nom}" aria-label="liée au thème {mode.nom}"></i>{/if}
								<small>{p.pivot}</small>
							</button>
						</li>
					{/each}
				</ul>
			{:else}
				<p class="legende">Chargement…</p>
			{/if}
		{:else}
		<p class="salle__rubrique">{jauges.length ? 'Questions du thème' : 'Lire la carte'}</p>
		<ul>
			{#each jauges.length ? [mode] : C.dimensions as m, i (m.id)}
				<li>
					{#if jauges.length}
						<p class="salle__theme-ouvert">{m.nom}</p>
					{:else}
						<button type="button" class="salle__mode" aria-pressed={m.id === modeId} onclick={() => changerMode(m.id)}>
							<kbd aria-hidden="true">{i + 1}</kbd><span>{m.nom}</span>
						</button>
					{/if}
					{#if m.id === modeId}
						{#if m.questions?.length}
							<ul class="salle__questions" aria-label="Questions : {m.nom}">
								{#each m.questions as q (q.id)}
									<li>
										<button type="button" class="salle__question-bouton" aria-pressed={q.id === question?.id} onclick={() => changerQuestion(q.id)}>{q.nom}</button>
										{#if q.id === question?.id && q.couches.length > 1}
											<ul class="salle__couches" aria-label="Couches de la question">
												{#each q.couches.map(coucheDe).filter(Boolean) as c (c.slug)}
													<li><button type="button" aria-pressed={c.slug === couche?.slug} onclick={() => changerCouche(c.slug)}><i class="salle__glyphe salle__glyphe--{c.mode}" aria-hidden="true"></i>{c.titre}</button></li>
												{/each}
											</ul>
										{/if}
									</li>
								{/each}
							</ul>
							<details class="salle__toutes">
								<summary>Toutes les couches <small class="num">{m.couches.length}</small></summary>
								<ul class="salle__couches" aria-label="Toutes les couches : {m.nom}">
									{#each m.couches as c (c.slug)}
										<li><button type="button" aria-pressed={c.slug === couche?.slug} onclick={() => changerCouche(c.slug)}><i class="salle__glyphe salle__glyphe--{c.mode}" aria-hidden="true"></i>{c.titre}</button></li>
									{/each}
								</ul>
							</details>
						{:else}
							<ul class="salle__couches" aria-label="Couches : {m.nom}">
								{#each m.couches as c (c.slug)}
									<li><button type="button" aria-pressed={c.slug === couche?.slug} onclick={() => changerCouche(c.slug)}><i class="salle__glyphe salle__glyphe--{c.mode}" aria-hidden="true"></i>{c.titre}</button></li>
								{/each}
							</ul>
						{/if}
					{/if}
				</li>
			{/each}
		</ul>
		{#if roles.length}
			<div class="salle__familles-theme" role="group" aria-label="Lieux de la question sur la carte">
				<p class="salle__rubrique">Lieux de la question</p>
				{#each rolesIci as r (r.i)}
					<button type="button" class="salle__famille" aria-pressed={!masquees[r.i]} title={masquees[r.i] ? 'Montrer sur la carte' : 'Cacher de la carte'} onclick={() => (masquees = { ...masquees, [r.i]: !masquees[r.i] })}>
						{@render puceRole(r)}<span>{r.role}</span><small class="num" title="sur le territoire de cette page">{r.pret ? nombre(r.ici) : '…'}</small>
					</button>
				{/each}
				<button type="button" class="salle__vers-lieux" onclick={() => ouvrirOnglet('lieux')}>Lire la liste et les fiches</button>
			</div>
		{/if}
		{/if}
		{#if enCompetence}
			<label class="salle__choix-mobile">
				<span class="sr-only">Politique publique</span>
				<select value={politiqueId} onchange={(ev) => changerPolitique(ev.currentTarget.value)}>
					{#each competences?.politiques ?? [] as p (p.id)}<option value={p.id}>{p.titre} · {p.pivot}</option>{/each}
				</select>
			</label>
		{:else if mode.questions?.length}
			<label class="salle__choix-mobile">
				<span class="sr-only">Question</span>
				<select value={question?.id} onchange={(ev) => changerQuestion(ev.currentTarget.value)}>
					{#each mode.questions as q (q.id)}<option value={q.id}>{q.nom}</option>{/each}
				</select>
			</label>
		{/if}
		{#if !enCompetence}
		<label class="salle__choix-mobile">
			<span class="sr-only">Couche</span>
			<select value={couche?.slug} onchange={(ev) => changerCouche(ev.currentTarget.value)}>
				{#if question}
					<optgroup label="Pour cette question">
						{#each question.couches.map(coucheDe).filter(Boolean) as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
					</optgroup>
					<optgroup label="Toutes les couches du thème">
						{#each mode.couches.filter((c) => !question.couches.includes(c.slug)) as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
					</optgroup>
				{:else}
					{#each mode.couches as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
				{/if}
			</select>
		</label>
		{/if}
		<button type="button" class="salle__bouton-calques" aria-expanded={calquesOuverts} aria-controls="salle-calques" onclick={() => (calquesOuverts = !calquesOuverts)}>Calques</button>
		<fieldset class="salle__calques" id="salle-calques" class:ouvert={calquesOuverts}>
			<legend>Calques</legend>
			<label><input type="checkbox" bind:checked={voirLimites} /> Limites des intercommunalités</label>
			<label><input type="checkbox" checked={voirLieux} onchange={(ev) => basculerLieux(ev.currentTarget.checked)} /> Lieux du thème</label>
			{#if C.quartiers}<label><input type="checkbox" checked={voirQuartiers} onchange={(ev) => basculerQuartiers(ev.currentTarget.checked)} /> Quartiers (IRIS)</label>{/if}
			{#each calques ?? [] as k (k.id)}<label><input type="checkbox" checked={!!actifs[k.id]} onchange={(ev) => basculerCalque(k, ev.currentTarget.checked)} /> {k.titre}</label>{/each}
		</fieldset>
	</nav>

	<div class="salle__carte at-carte" bind:this={conteneur} bind:clientWidth={largeurPx} bind:clientHeight={hauteurPx}>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions : les flèches et +/− déplacent la carte ; les listes du panneau et de la page sont l'équivalent au clavier des clics -->
		<svg
			bind:this={svg}
			viewBox={vb}
			role="img"
			tabindex="0"
			aria-label="Carte de {t.nom}, par {niveau === 'epci' ? 'intercommunalité' : 'commune'} : {vueCouche?.titre ?? couche?.titre ?? 'sans couche'}{lieuxCarte && poisCarte.length ? `, avec les lieux du thème ${mode.nom}` : ''}. Flèches pour déplacer, plus et moins ou la molette pour zoomer, L pour montrer ou cacher les lieux."
			class:salle__svg--saisie={saisie}
			onpointerdown={presser}
			onpointermove={bouger}
			onpointerup={relacher}
			onpointercancel={relacher}
			onpointerleave={() => (survol = null)}
		>
			<defs>
				<pattern id="s-hachure-secret" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
					<rect width="10" height="10" fill="var(--surface-sourde)" /><line x1="0" y1="0" x2="0" y2="10" stroke="var(--donnees-secret)" stroke-width="3" />
				</pattern>
				<pattern id="s-hachure-absent" width="14" height="14" patternUnits="userSpaceOnUse">
					<rect width="14" height="14" fill="var(--donnees-sans)" /><circle cx="7" cy="7" r="1.8" fill="var(--donnees-secret)" />
				</pattern>
				{#if enCompetence}
					<!-- Qui tient la compétence : motifs à taille d'écran constante (au palier de zoom), pas en unités de la carte. -->
					{@const u = 7 / pxPalier}
					<pattern id="s-porteur-soi" width={u} height={u} patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
						<rect width={u} height={u} fill="var(--salle-porteur-soi-fond)" /><rect width={u * 0.4} height={u} fill="var(--salle-porteur-soi)" />
					</pattern>
					{#each [0, 1, 2, 3] as k (k)}
						<pattern id="s-porteur-h{k}" width={u} height={u} patternUnits="userSpaceOnUse" patternTransform="rotate(135)">
							<rect width={u} height={u} fill="var(--salle-porteur-{k})" /><rect width={u * 0.42} height={u} fill="var(--carte-fond)" opacity="0.75" />
						</pattern>
					{/each}
				{/if}
				{#each Object.entries(MAQUETTES) as [type, m] (type)}
					<g id="iso-{type}" transform="translate({m.dx.toFixed(1)} {m.dy.toFixed(1)})">
						{#each m.morceaux as [face, chemin], k (k)}<path class="iso-{face}" d={chemin} />{/each}
					</g>
				{/each}
				{#each Object.entries(ACTEURS) as [forme, m] (forme)}
					<g id="act-{forme}" transform="translate({m.dx.toFixed(1)} {m.dy.toFixed(1)})">
						{#each m.morceaux as [face, chemin], k (k)}<path class="iso-{face}" d={chemin} />{/each}
					</g>
				{/each}
				{#each Object.entries(SOCLES) as [n, morceaux] (n)}
					<g id="socle-{n}">{#each morceaux as [face, chemin], k (k)}<path class="iso-{face}" d={chemin} />{/each}</g>
				{/each}
			</defs>
			{#if fond}
				<!-- En s'approchant, l'aplat s'efface un peu : le plan qu'il porte se lit. -->
				<g class="salle__communes" class:salle__communes--competence={enCompetence} style:opacity={axes && palier === 'rues' ? 0.38 : axes && detaille ? 0.6 : null}>
					{#each communesVues as c (c.c)}
						{@const f = teinte(c)}
						<!-- De loin, le trait prend la couleur de l'aplat : les limites communales s'effacent. -->
						<path d={c.d} data-c={c.c} fill={f} style:stroke={niveau === 'epci' && !soulignes.has(c.c) ? f : null} class:hors={niveau === 'commune' && parente !== null && c.e !== parente} class:semblable={soulignes.has(c.c)} class:eteinte={perimetre !== null && !soulignes.has(c.c)} />
					{/each}
				</g>
			{:else if C.voisinage.length}
				<g class="salle__communes salle__communes--attente">
					{#each C.voisinage as c (c.c)}<path d={c.d} class:hors={!membre(c)} />{/each}
				</g>
			{:else}
				<image href={lienApercu('situation')} x="0" y="0" width={C.largeur} height={C.hauteur} />
			{/if}
			{#if fond && calquesVus.length}
				<!-- Un voile sous l'occupation du sol et les carreaux : l'aplat des communes ne s'y mêle pas. -->
				{#if calquesVus.some((k) => k.id !== 'relief')}<rect class="salle__voile" x="0" y="0" width={C.largeur} height={C.hauteur} />{/if}
				{#each calquesVus as k (k.id)}
					{#if k.type === 'image'}
						<image class="salle__calque salle__calque--{k.id}" href={lienCalque(k.href)} x={k.x} y={k.y} width={k.largeur} height={k.hauteur} preserveAspectRatio="none" />
					{:else if k.type === 'chemins' && carreaux}
						<g class="salle__calque salle__calque--{k.id}" transform="scale({carreaux.echelle})">
							{#each carreaux.classes as c, i (i)}<path d={c.d} fill="var({c.teinte})" />{/each}
						</g>
					{/if}
				{/each}
			{/if}
			{#if voirQuartiers && quartiers && qc}
				<g class="salle__quartiers" transform="matrix({quartiers.transformation[0]} 0 0 {quartiers.transformation[0]} {quartiers.transformation[1]} {quartiers.transformation[2]})">
					{#each quartiers.quartiers as q (q.c)}
						{@const v = qc.valeurs[q.c]}
						<path d={q.d} data-q={q.c} fill={v && 'k' in v ? `var(${qc.classes[v.k].teinte})` : 'url(#s-hachure-absent)'} vector-effect="non-scaling-stroke" />
					{/each}
				</g>
			{/if}
			{#if fond && plan && axes}
				<!-- Plan (BD TOPO) : eau, zones de la question, routes hiérarchisées, voies ferrées. Coordonnées au vingtième
				     d'unité du fond ; traits d'épaisseur fixe à l'écran. -->
				<g class="plan" class:plan--loin={niveau === 'epci'} class:plan--detaille={detaille} class:plan--rues={palier === 'rues'} transform="scale({plan.echelle})" aria-hidden="true">
					{#if detaille}
						{#each tuilesVues as [cle, tu] (cle)}{#each tu.plans as pl, k (k)}<path class="plan__lac" d={pl[0]} />{/each}{/each}
					{/if}
					{#if detaille}
						<!-- Fond de ville : toutes les autres zones de la BD TOPO, teintées par catégorie (santé, enseignement, sport…),
						     sans contour fort : on reconnaît un hôpital, un campus, un stade, sans qu'ils disputent la question. -->
						{#each tuilesVues as [cle, tu] (cle)}{#each tu.zones as z, k (k)}{#if !roleDeNature.has(plan.natures[z[1]])}<path class="plan__fond plan__fond--{CATEGORIES_ZONES[plan.categories[z[0]]] ?? 'autre'}" d={z[6]} />{/if}{/each}{/each}
					{/if}
					{#each zonesVues as z (z.id)}<path class="plan__zone" class:survolee={survol?.zone?.id === z.id} d={z.d} data-z={z.id} />{/each}
					<path class="plan__riviere" d={axes.eau} />
					{#if detaille}
						{#each tuilesVues as [cle, tu] (cle)}<path class="plan__ruisseau" d={tu.eau} />{/each}
						{#if palier === 'rues'}{#each tuilesVues as [cle, tu] (cle)}<path class="plan__rue plan__rue--bord" d={tu.routes['4']} />{/each}{/if}
						{#each tuilesVues as [cle, tu] (cle)}<path class="plan__route3 plan__route3--bord" d={tu.routes['3']} />{/each}
						{#if palier === 'rues'}{#each tuilesVues as [cle, tu] (cle)}<path class="plan__rue" d={tu.routes['4']} />{/each}{/if}
						{#each tuilesVues as [cle, tu] (cle)}<path class="plan__route3" d={tu.routes['3']} />{/each}
					{/if}
					{#if niveau === 'commune'}<path class="plan__route2 plan__route2--bord" d={axes.routes['2']} />{/if}
					<path class="plan__route1 plan__route1--bord" d={axes.routes['1']} />
					{#if niveau === 'commune'}<path class="plan__route2" d={axes.routes['2']} />{/if}
					<path class="plan__route1" d={axes.routes['1']} />
					<path class="plan__fer" d={axes.fer} />
					<path class="plan__fer plan__fer--lgv" d={axes.lgv} />
					{#if detaille}{#each tuilesVues as [cle, tu] (cle)}<path class="plan__tram" d={tu.tram} />{/each}{/if}
				</g>
			{/if}
			{#if fond}
				{#if voirLimites || (niveau === 'epci' && !enCompetence)}<path class="salle__limite-epci" class:forte={niveau === 'epci' && !enCompetence} d={fond.epci} vector-effect="non-scaling-stroke" />{/if}
				<path class="salle__limite-dep" d={fond.departement} vector-effect="non-scaling-stroke" />
				{#each cercles as s (s.c)}<circle class="salle__cercle" cx={s.x} cy={s.y} r={s.r} data-c={parEpci ? fond.communes.find((c) => c.e === s.c)?.c : s.c} vector-effect="non-scaling-stroke" />{/each}
				{#if echelle === 'commune' && parente && fond.contours_epci?.[parente]}<path class="salle__parente" d={fond.contours_epci[parente]} vector-effect="non-scaling-stroke" />{/if}
				{#if echelle === 'commune' && parCode.get(t.code)}<path class="salle__propre" d={parCode.get(t.code).d} vector-effect="non-scaling-stroke" />
				{:else if echelle === 'epci' && fond.contours_epci?.[t.code]}<path class="salle__propre" d={fond.contours_epci[t.code]} vector-effect="non-scaling-stroke" />{/if}
				{#if survol?.type === 'epci' && fond.contours_epci?.[survol.e.c]}<path class="salle__survol" d={fond.contours_epci[survol.e.c]} vector-effect="non-scaling-stroke" />
				{:else if survol?.type === 'commune'}<path class="salle__survol" d={survol.c.d} vector-effect="non-scaling-stroke" />{/if}
			{/if}
			{#if perimetre && lieuChoisi && perimetre.id === lieuChoisi.id}
				<!-- Le lieu relié à son périmètre : on voit d'où il agit. -->
				<circle class="salle__ancre" cx={lieuChoisi.x} cy={lieuChoisi.y} r={7 / pxPalier} vector-effect="non-scaling-stroke" />
			{/if}
			{#each etiquettesPlan as e, i (i)}
				{#if e.type === 'route'}
					<g class="plan__numero plan__numero--{e.n[0]}" transform="translate({e.x} {e.y})" aria-hidden="true">
						<rect x={-e.l / 2} y={-e.taille * 0.62} width={e.l} height={e.taille * 1.24} rx={e.taille * 0.22} />
						<text y={e.taille * 0.36} font-size={e.taille}>{e.n}</text>
					</g>
				{:else}
					<text class="plan__nom plan__nom--{e.type}" transform="translate({e.x} {e.y}) rotate({e.a})" y={e.taille * 0.35} font-size={e.taille} stroke-width={e.taille * 0.26} aria-hidden="true">{e.n}</text>
				{/if}
			{/each}
			{#if affiches.icones.length}
				<g class="salle__lieux">
					{#each affiches.icones as l (l.id)}
						{#if l.ancre}<line class="salle__attache" x1={l.ancre[0]} y1={l.ancre[1]} x2={l.x} y2={l.y} vector-effect="non-scaling-stroke" />{/if}
						{#if l.kind === 'monument'}
							<g class="salle__lieu toit-{toit(l.p)}" class:choisi={lieuChoisi?.id === l.id} class:survole={survol?.lieu?.id === l.id} data-p={l.id} transform="translate({l.x} {l.y}) scale({echelleIcone.toFixed(4)})">
								<ellipse class="salle__ombre" cx="0" cy="-2.5" rx="9.5" ry="4" />
								<use href="#iso-{l.type}" />
							</g>
						{:else}
							<g class="salle__lieu acteur fam-{l.famille}" class:choisi={lieuChoisi?.id === l.id} class:survole={survol?.lieu?.id === l.id} data-p={l.id} transform="translate({l.x} {l.y}) scale({echelleIcone.toFixed(4)})">
								<ellipse class="salle__ombre" cx="0" cy={l.socle ? 1 : -2} rx={l.socle ? 13 : 9.5} ry={l.socle ? 6 : 4} />
								{#if l.socle}<use class="salle__socle" href="#socle-{l.socle}" />{/if}
								<use href="#act-{l.forme}" transform={l.socle ? `translate(0 ${(-l.socle * MARCHE).toFixed(1)})` : undefined} />
							</g>
						{/if}
					{/each}
				</g>
			{/if}
			{#each enCompetence ? etiquettes.filter((e) => e.principale) : etiquettes as e (e.c)}
				<text class="salle__nom" class:principale={e.principale} class:salle__nom--epci={e.epci} x={e.x} y={e.y} font-size={e.taille}>{e.n}</text>
			{/each}
			{#each etiquettesPorteurs as e (e.k)}
				<!-- Le nom de la structure sur son territoire : la couleur n'est jamais seule à dire qui. -->
				<text class="salle__porteur-nom" x={e.x} y={e.y} font-size={e.taille} stroke-width={e.taille * 0.3} aria-hidden="true">{e.n}</text>
			{/each}
		</svg>

		<div class="salle__outils at-outils at-flottant">
			<button type="button" aria-label="Agrandir" onclick={() => zoomer(1.6)}>+</button>
			<button type="button" aria-label="Réduire" onclick={() => zoomer(1 / 1.6)}>−</button>
			<button type="button" aria-label="Revenir au cadre de {t.nom}" title="Revenir au cadre de {t.nom}" onclick={() => voler(cible)}>⌖</button>
			<button type="button" class="salle__bouton-lieux" aria-pressed={voirLieux} aria-label="Lieux du thème sur la carte" title={voirLieux ? 'Cacher les lieux du thème (L)' : 'Montrer les lieux du thème (L)'} onclick={() => basculerLieux()}>
				<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M3 8.2 10 4l7 4.2M4.5 8.6v6.6M8 8.6v6.6M12 8.6v6.6M15.5 8.6v6.6M2.8 16.4h14.4" /></svg>
			</button>
		</div>

		{#if fond}
			<div class="salle__echelle" aria-hidden="true"><i style:width="{metresBarre.px}px"></i><span>{metresBarre.texte}</span></div>
		{/if}

		<div class="salle__repere-haut" bind:clientHeight={hautRepere}>
			<nav class="salle__fil at-flottant" aria-label="Rattachement de {t.nom}">
				<ol>
					{#each filCarte as f (f.niveau)}
						<li>{#if f.courant}<button type="button" class="salle__fil-fiche" aria-current="page" aria-expanded={ficheOuverte} aria-controls="salle-fiche" title="Ouvrir la fiche de {f.nom}" onclick={() => (ficheOuverte ? fermerFiche() : ouvrirFiche())}>{f.nom}<i aria-hidden="true">▸</i></button>{:else if !f.slug}<b>{f.nom}</b>{:else}<a href={lienGarde(f.niveau, f.slug)}>{f.nom}</a>{/if}</li>
					{/each}
				</ol>
			</nav>
			<div class="salle__niveaux at-flottant" role="group" aria-label="Niveau de la carte, selon le zoom">
				<button type="button" aria-pressed={niveau === 'epci'} onclick={() => allerNiveau('epci')}>Intercommunalités</button>
				<button type="button" aria-pressed={niveau === 'commune'} onclick={() => allerNiveau('commune')}>Communes</button>
			</div>
		</div>

		{#if survol}
			<!-- Lecture du survol, rangée sur le côté (les listes du panneau en sont l'équivalent au clavier). -->
			<div class="salle__fiche-survol at-flottant" class:a-gauche={ficheAGauche || ficheOuverte} style:top={ficheAGauche || ficheOuverte ? `${hautRepere + 20}px` : null} aria-hidden="true">
				{#if survol.type === 'lieu'}
					{@const p = survol.lieu}
					<p class="salle__fiche-rang"><i class="salle__puce {p.kind === 'monument' ? `toit-${toit(p.p)}` : `fam-${p.famille}`}"></i>{nomFamille(p.famille)} · {parCode.get(p.c)?.n}</p>
					<b class="salle__fiche-nom">{p.n}</b>
					{#if p.kind === 'monument'}<span>{libelleLieu(p)}</span>
					{:else if p.kind === 'employeur'}<span>{activiteDe(p) ?? R?.formes?.[p.forme]}{p.e ? ` · ${p.e}` : ''}</span>
					{:else}<span>{R?.formes?.[p.forme]} · agit sur {R?.ressorts?.[p.ressort]?.nom?.toLowerCase()}</span>{/if}
					{#if p.servies}<small>{p.servies.length} communes rattachées par l'annuaire de l'administration</small>{/if}
					<small class="salle__fiche-action">Cliquer pour ouvrir sa fiche</small>
				{:else if survol.type === 'zone'}
					{@const z = survol.zone}
					<p class="salle__fiche-rang"><i class="salle__puce salle__puce--zone"></i>{roles[z.role]?.role ?? z.categorie}{z.c && parCode.get(z.c) ? ` · ${parCode.get(z.c).n}` : ''}</p>
					<b class="salle__fiche-nom">{z.n || z.nature}</b>
					<span>{z.nature}{z.ha >= 0.1 ? ` · ${formaterNombre(z.ha, z.ha < 10 ? 1 : 0)} ha` : ''}</span>
					<small>Zone d'activité ou d'intérêt tracée par la BD TOPO de l'IGN</small>
				{:else if survol.type === 'quartier'}
					{@const q = quartiers?.quartiers.find((x) => x.c === survol.code)}
					<p class="salle__fiche-rang">Quartier · {t.nom}</p>
					<b class="salle__fiche-nom">{q?.n}</b>
					<span class="salle__fiche-couche">{qc?.titre}</span>
					<b class="num salle__fiche-valeur">{qc?.valeurs[survol.code]?.t ?? qc?.valeurs[survol.code]?.m ?? 'non disponible'}</b>
				{:else}
					{@const ensemble = survol.type === 'epci'}
					{@const v = ensemble && parEpci ? donnees.epci.valeurs[survol.e.c] : donnees?.valeurs[survol.c.c]}
					<p class="salle__fiche-rang">{ensemble ? `Intercommunalité · ${d.departement.nom}` : `Commune${survol.e ? ` · ${court(survol.e.n)}` : ''}`}</p>
					<b class="salle__fiche-nom">{ensemble ? survol.e.n : survol.c.n}</b>
					{#if ensemble}<small>{nombre(membresEpci.get(survol.e.c) ?? 0)} communes du département</small>{/if}
					{#if enCompetence && polComp && !ensemble}
						{@const v = porteurDe.get(survol.c.c)}
						<span class="salle__fiche-couche">{polComp.pivot}</span>
						{#if v === undefined || v === null}
							<b class="salle__fiche-porteur">Aucune structure connue</b>
							<small>Aucun groupement ne déclare cette compétence pour la commune dans le registre.</small>
						{:else}
							{#each listePorteurs(v) as k (k)}
								<b class="salle__fiche-porteur"><i class:soi={k === 0} style:background={k === 0 ? null : pastille(k)}></i>{k === 0 ? `La commune elle-même` : porteur(k)?.nom}</b>
								{#if k !== 0}<small>{porteur(k)?.nature}{porteur(k)?.a_la_carte ? ' · syndicat à la carte' : ''}</small>{/if}
							{/each}
							{#if Array.isArray(v)}<small>Le registre dit que ces {v.length} structures couvrent la commune, pas laquelle y agit.</small>{/if}
							{#if communesLoi.has(survol.c.c)}<small>D'après la loi, aucun groupement ne la déclarant{polComp.fondements?.[String(v)] ? ` : ${polComp.fondements[String(v)]}` : ''}.</small>{/if}
							{#if communesIncertaines.has(survol.c.c)}<small>Syndicat à la carte : le registre ne dit pas quels membres lui ont confié la compétence.</small>{/if}
						{/if}
					{:else if vueCouche}
						<span class="salle__fiche-couche">{vueCouche.titre}{ensemble && !parEpci ? ` · ${survol.c.n}` : ''}</span>
						<b class="num salle__fiche-valeur">{#if v?.t !== undefined}{v.t} <small>{donnees.unite}</small>{#if v.o}<small class="salle__origine">{v.o}</small>{/if}{:else}{v?.m ?? (donnees ? 'non disponible' : '…')}{/if}</b>
					{/if}
					<small class="salle__fiche-action">{survol.href ? `Cliquer pour ouvrir ${ensemble ? "l'intercommunalité" : 'la commune'}` : 'Territoire de cette page : cliquer pour sa fiche'}</small>
				{/if}
			</div>
		{/if}

		{#if ficheOuverte}
			{#if traitFiche}
				<!-- Le trait qui relie la fiche à son territoire : il suit la carte quand on la déplace. -->
				<svg class="salle__trait" width={largeurPx} height={hauteurPx} aria-hidden="true">
					<path d="M{traitFiche.x1} {traitFiche.y1} L{traitFiche.x} {traitFiche.y}" />
					<circle cx={traitFiche.x} cy={traitFiche.y} r="4" />
				</svg>
			{/if}
			<div class="salle__fiche-ancree at-flottant" id="salle-fiche" role="dialog" aria-label="Fiche de {t.nom}" bind:this={ficheEl} class:basse={ficheBasse} style:top={ficheBasse ? null : `${hautRepere + 18}px`} style:max-height={ficheBasse ? null : `calc(100% - ${hautRepere + 30}px)`}>
				<div class="fiche__tete">
					<p class="surtitre">{echelle === 'commune' ? 'Commune' : echelle === 'epci' ? 'Intercommunalité' : 'Département'}</p>
					<b>{t.nom}</b>
					<button type="button" class="fiche__fermer" aria-label="Fermer la fiche" onclick={fermerFiche}>×</button>
				</div>
				{#each RUBRIQUES_FICHE as [id, titre] (id)}
					<section class="fiche__rubrique" class:ouverte={ficheRubrique === id}>
						<h4><button type="button" aria-expanded={ficheRubrique === id} onclick={() => (ficheRubrique = ficheRubrique === id ? null : id)}>{titre}<i aria-hidden="true"></i></button></h4>
						{#if ficheRubrique === id}
							{#if id === 'tient'}
								{#if tientIci}
									<ul class="fiche__tient">
										{#each tientIci as x (x.id)}
											<li>
												<button type="button" title="Voir sur la carte qui l'exerce : {x.pivot}" aria-pressed={enCompetence && politiqueId === x.id} onclick={() => voirCompetence(x.id)}>
													<span>{x.titre}</span>
													<b><i class:soi={x.soi} style:background={x.pastille} aria-hidden="true"></i>{x.texte}</b>
												</button>
											</li>
										{/each}
									</ul>
									<p class="legende">Registre des groupements (BANATIC), ou la loi à défaut. Cliquer une ligne pour la voir sur la carte.</p>
								{:else}
									<p class="legende">Chargement…</p>
								{/if}
							{:else if id === 'moyens'}
								{#if C.budget}
									<p class="fiche__sous">Son budget, {C.budget.annee}</p>
									<ul class="fiche__moyens fiche__budget">
										{#each C.budget.lignes as l (l.libelle)}
											<li><span>{l.libelle}</span><b class="num">{l.nombre}{' '}<small>{l.unite}</small></b></li>
										{/each}
									</ul>
									<p class="legende">Budget principal {echelle === 'epci' ? "de l'intercommunalité" : 'du département'} ({C.budget.source ?? 'OFGL'}) ; le thème « Finances locales » le met à côté de celui de ses communes.</p>
								{/if}
								{#if moyens.length}
									{#if C.budget}<p class="fiche__sous">Ses communes, additionnées</p>{/if}
									<ul class="fiche__moyens">
										{#each moyens as m (m.id)}
											<li>
												<button type="button" aria-describedby={bulle?.j === m.dimension ? 'salle-bulle' : undefined} onclick={(ev) => epinglerMesure(m, ev.currentTarget)} onpointerenter={(ev) => survolerJauge(m, ev.currentTarget, ev)} onpointerleave={quitterJauge} onfocus={(ev) => survolerJauge(m, ev.currentTarget)} onblur={quitterJauge}>
													<span>{m.libelle}</span>
													{#if m.nombre}<b class="num">{m.nombre}{' '}<small>{m.unite}</small>{#if m.position}{' '}<i class="fiche__signe" title={m.positionTexte}>{SIGNE_POSITION[m.position]}</i>{/if}</b>{:else}<small class="fiche__etat">{m.etat}</small>{/if}
												</button>
											</li>
										{/each}
									</ul>
									{#if echelle !== 'commune' && !C.budget}<p class="legende">Mesures de ses communes, additionnées : les comptes {echelle === 'epci' ? "de l'intercommunalité elle-même" : 'du département lui-même'} ne sont pas disponibles.</p>{/if}
									{#if moyens.some((m) => m.position)}<p class="legende">▲ ● ▼ : au-dessus, dans ou au-dessous de la moitié centrale des communes semblables. Survoler pour le détail.</p>{/if}
								{:else if !C.budget}
									<p class="legende">Pas encore disponible : aucun compte publié pour ce territoire.</p>
								{/if}
							{:else if !chaines || !communActeurs}
								<p class="legende">{d.politiques ? 'Chargement…' : 'Pas encore disponible pour ce territoire.'}</p>
							{:else if id === 'decide'}
								{@const soi = chaines.liens?.soi ?? chaines.politiques.flatMap((p) => p.chaine.decide ?? []).find((e) => e.acteur === 'departement')}
								{#if soi}
									<p>{soi.texte}</p>
									{#if soi.personnes?.length}<ul class="fiche__liste">{#each soi.personnes as x, i (i)}<li><span>{x.fonction}</span>{' '}<b>{x.nom}</b>{#if x.hatvp}{' '}<a href={x.hatvp} rel="external">déclarations (HATVP)</a>{/if}</li>{/each}</ul>{/if}
								{:else}
									<p class="legende">Pas encore disponible pour ce territoire.</p>
								{/if}
							{:else if id === 'avec'}
								{@const gs = chaines.liens?.groupements ?? []}
								{#if gs.length}
									<ul class="fiche__liste">
										{#each gs.slice(0, 7) as g (g.acteur)}
											<li>
												<b>{nomCourt(nomActeur(g.acteur) ?? '')}</b>
												<small>{g.sieges ? `${pluriel(g.sieges, 'délégué')} ; ` : ''}{g.par.length ? `par ${g.par.map((x) => nomCourt(nomActeur(x) ?? '')).join(', ')} ; ` : ''}{g.politiques.length ? g.politiques.map(minusculeInitiale).join(', ') : pluriel(g.competences, 'compétence')}</small>
											</li>
										{/each}
									</ul>
									{#if gs.length > 7}<button type="button" class="lien" onclick={() => ouvrirFenetre('liens')}>Les {nombre(gs.length)} groupements, dans la fenêtre « Acteurs »</button>{/if}
								{:else}
									<p class="legende">{echelle === 'departement' ? 'Pas encore disponible pour le département.' : 'Aucun groupement recensé.'}</p>
								{/if}
							{:else if id === 'controle' && echelle === 'departement'}
								<p class="legende">Pas encore disponible pour le département : le contrôle de ses actes relève d'articles du code qui ne sont pas encore saisis.</p>
							{:else if id === 'controle'}
								{@const etat = chaines.liens?.etat ?? chaines.politiques[0]?.chaine.controle ?? []}
								<ul class="fiche__liste">
									{#each etat.filter((e) => e.acteur && !e.acteur.startsWith('g:')) as e, i (i)}
										<li><b>{nomActeur(e.acteur)}</b><small>{e.texte}{e.fondement ? ` (${e.fondement})` : ''}</small></li>
									{/each}
								</ul>
								{#if chaines.liens?.sans_tutelle}<p class="legende">{chaines.liens.sans_tutelle.texte}</p>{/if}
							{/if}
						{/if}
					</section>
				{/each}
			</div>
		{/if}

		<div class="salle__legende at-flottant" class:repliee={!legendeOuverte} class:sous-fiche={ficheOuverte && ficheBasse}>
			{#if enCompetence}
				<button type="button" class="salle__legende-titre" aria-expanded={legendeOuverte} aria-controls="salle-legende-detail" onclick={() => (legendeOuverte = !legendeOuverte)}>
					<span>{polComp ? `${polComp.pivot[0].toUpperCase()}${polComp.pivot.slice(1)}` : 'Qui tient la compétence'} <small>(qui l'exerce)</small></span><i aria-hidden="true"></i><span class="sr-only">{legendeOuverte ? 'Replier la légende' : 'Déplier la légende'}</span>
				</button>
				<div id="salle-legende-detail" aria-live="polite" hidden={!legendeOuverte}>
					{#if vuesCompetence}
						{@const V = vuesCompetence}
						<ul class="salle__legende-porteurs">
							{#each V.porteurs.slice(0, 8) as x (x.k)}
								<li>
									<button type="button" aria-pressed={perimetre?.id === `porteur:${x.k}`} title="Souligner ses communes sur la carte" onclick={() => montrerPorteur(x.k)}>
										<i style:background={pastille(x.k)}></i><span>{nomCourt(x.nom)}</span><small class="num">{x.n ? nombre(x.n) : ''}{#if x.partagees}<em>{x.n ? ' + ' : ''}{nombre(x.partagees)} partagée{x.partagees > 1 ? 's' : ''}</em>{/if}</small>
									</button>
								</li>
							{/each}
							{#if V.porteurs.length > 8}<li class="salle__legende-reste">et {pluriel(V.porteurs.length - 8, 'autre structure', 'autres structures')} dans le cadre (zoomer, ou survoler une commune)</li>{/if}
							{#if V.soi}<li><i class="case-soi"></i><span>La commune elle-même</span><small class="num">{nombre(V.soi)}</small></li>{/if}
							{#each V.plusieurs as x (x.i)}<li><i style:background="var(--salle-plusieurs-{x.i})"></i><span>{x.i === 4 ? '4 structures ou plus' : `${x.i} structures`}</span><small class="num">{nombre(x.n)}</small></li>{/each}
							{#if V.aucune}<li><i class="case-absent"></i><span>Aucune structure connue</span><small class="num">{nombre(V.aucune)}</small></li>{/if}
						</ul>
						<p class="legende">Nombre de communes dans le cadre. Cliquer une structure souligne ses communes.</p>
					{:else}
						<p class="legende">Chargement…</p>
					{/if}
				</div>
				<p class="salle__source"><Provenance famille="administratif" familles={d.provenances?.familles} /> DGCL, registre des groupements (BANATIC) ; la loi à défaut</p>
			{:else if vueCouche}
				<button type="button" class="salle__legende-titre" aria-expanded={legendeOuverte} aria-controls="salle-legende-detail" onclick={() => (legendeOuverte = !legendeOuverte)}>
					<span>{vueCouche.titre}{#if vueCouche.unite} <small>({vueCouche.unite})</small>{/if}</span><i aria-hidden="true"></i><span class="sr-only">{legendeOuverte ? 'Replier la légende' : 'Déplier la légende'}</span>
				</button>
				<div id="salle-legende-detail" aria-live="polite" hidden={!legendeOuverte}>
					{#if vueCouche.mode === 'symboles'}
						<p class="legende">Surface du cercle proportionnelle à la valeur{parEpci ? ', par intercommunalité' : ''}.</p>
					{:else if classes}
						<ul>
							{#each classes.classes as k (k.libelle)}<li><i style:background="var({k.teinte})"></i><span class="num">{k.libelle}</span><small>{k.n}</small></li>{/each}
							{#each classes.etats ?? [] as e (e.mot)}<li><i class:case-secret={e.mot === 'Secret statistique'} class:case-absent={e.mot !== 'Secret statistique'}></i><span>{e.mot}</span><small>{e.n}</small></li>{/each}
						</ul>
						{#if parEpci}<p class="legende">Par intercommunalité : valeurs recalculées depuis leurs communes. Zoomer pour les communes.</p>{:else if niveau === 'epci'}<p class="legende">Par commune : cet indicateur ne se recalcule pas par intercommunalité.</p>{/if}
					{:else}
						<p class="legende">Chargement…</p>
					{/if}
				</div>
				<!-- Source et période restent lisibles, légende repliée ou non. -->
				{#if donnees}<p class="salle__source"><Provenance famille={fam(donnees.source)} familles={d.provenances?.familles} /> {donnees.source}{donnees.periode ?? vueCouche.periode ? ` · ${(donnees.periode ?? vueCouche.periode).replace('-', ' à ')}` : ''}</p>{/if}
			{/if}
			{#if voirQuartiers && qc}
				<div class="salle__legende-quartiers" hidden={!legendeOuverte}>
					<p>Quartiers : <select bind:value={quartierCouche} aria-label="Indicateur des quartiers">{#each quartiers.couches as k, i (k.id)}<option value={i}>{k.titre}</option>{/each}</select></p>
					<ul>{#each qc.classes as k (k.libelle)}<li><i style:background="var({k.teinte})"></i><span class="num">{k.libelle}</span></li>{/each}</ul>
				</div>
				<p class="salle__source">Quartiers : {quartiers.source}{quartiers.periode ? ` · ${quartiers.periode}` : ''} ; classes établies entre les quartiers de la commune.</p>
			{/if}
			{#each calquesVus as k (k.id)}
				<div class="salle__legende-calque" hidden={!legendeOuverte}>
					<p><b>{k.titre}</b>{#if k.unite} <small>({k.unite})</small>{/if}</p>
					{#if k.classes?.length}
						<ul>
							{#each k.classes as c (c.libelle)}<li><i style:background="var({c.teinte ?? c.jeton})"></i><span class="num">{c.libelle}</span>{#if c.part != null}<small>{c.part.toLocaleString('fr-FR')} %</small>{/if}</li>{/each}
						</ul>
					{/if}
					<p class="legende">{k.legende}</p>
				</div>
				<p class="salle__source"><Provenance famille={fam(k.producteur)} familles={d.provenances?.familles} /> {k.producteur}{k.periode ? ` · ${k.periode}` : ''}</p>
			{/each}
			{#if lieuxCarte && (famillesCarte.length || zonesVues.length) && legendeOuverte}
				<div class="salle__legende-lieux">
					<p class="salle__legende-sur">
						<b>{question?.nom ?? 'Lieux du thème'}</b> ·
						{palier === 'loin' ? `de loin, ce qui agit au-delà d'une commune${S.loin ? ` et les établissements d'au moins ${nombre(SALARIES[S.loin])} salariés` : ''}` : palier === 'communes' ? `les organismes et les établissements d'au moins ${nombre(SALARIES[S.communes])} salariés` : `les établissements d'au moins ${nombre(SALARIES[S.rues])} salariés`}.
						{#if affiches.caches + enAttente > 0}<span class="salle__legende-attente">{nombre(affiches.caches + enAttente)} autre{affiches.caches + enAttente > 1 ? 's' : ''} dans le cadre, posé{affiches.caches + enAttente > 1 ? 's' : ''} en s'approchant ; tous dans la liste.</span>{/if}
					</p>
					{#if zonesVues.length}<p class="salle__legende-codes"><span><i class="salle__puce--zone"></i>zones de la question (BD TOPO)</span></p>{/if}
					<p class="salle__legende-codes">
						{#each famillesCarte.filter((f) => f !== 'patrimoine') as f (f)}<span><i class="fam-{f}"></i>{nomFamille(f)}</span>{/each}
						{#if famillesCarte.includes('patrimoine')}<span><i class="toit-classe"></i>classé</span><span><i class="toit-inscrit"></i>inscrit</span><span><i class="toit-musee"></i>musée de France</span>{/if}
					</p>
					{#if famillesCarte.some((f) => f !== 'patrimoine')}
						<p class="legende">Couleur du toit : qui en est responsable. Survoler un lieu pour son nom.</p>
					{/if}
				</div>
			{/if}
		</div>
	</div>

	<aside class="salle__panneau" aria-label="Lecture de {t.nom}">
		<div class="salle__onglets" role="tablist" aria-label="Panneau">
			{#each ONGLETS as o (o.id)}
				<button type="button" role="tab" id="onglet-{o.id}" aria-selected={onglet === o.id} aria-controls="volet-{o.id}" onclick={() => ouvrirOnglet(o.id)}>{o.nom}</button>
			{/each}
		</div>

		<div class="salle__volet" role="tabpanel" id="volet-{volet}" aria-labelledby="onglet-{volet}" bind:this={panneau}>
			{#if volet === 'essentiel'}
				{#if enCompetence}
					{@const pc = chaines?.politiques?.find((x) => x.id === politiqueId)}
					{@const I = competenceIci}
					{@const D = competenceDepartement}
					<header class="essentiel__tete">
						<p class="surtitre">Qui tient la compétence</p>
						<h3 class="essentiel__question">{polComp?.titre ?? '…'}</h3>
						{#if polComp}<p class="legende">Compétence lue sur la carte : {polComp.pivot}.</p>{/if}
					</header>
					{#if pc}<p class="essentiel__lecture competence__resume">{pc.resume}</p>{/if}
					{#if I && I.porteurs.length + I.aucune}
						<section class="essentiel__bloc">
							<h4>{echelle === 'commune' ? `À ${t.nom}` : `Sur les ${nombre(I.total)} communes de ${t.nom}`}</h4>
							<ul class="competence__porteurs">
								{#each I.porteurs as x (x.k)}
									{@const P = porteur(x.k)}
									<li>
										<i class:soi={x.k === 0} style:background={x.k === 0 ? null : pastille(x.k)} aria-hidden="true"></i>
										<span>
											{#if x.k === 0}<b>{echelle === 'commune' ? `${t.nom}, elle-même` : 'Chaque commune, elle-même'}</b>
											{:else if P?.page}<a href={lienGarde(P.page.type, P.page.slug)}><b>{P.nom}</b></a>
											{:else}<b>{P?.nom}</b>{/if}
											{#if x.k !== 0}<small>{P?.nature}{P?.a_la_carte ? ' · syndicat à la carte' : ''}</small>{/if}
										</span>
										{#if echelle !== 'commune'}<small class="num">{x.seule ? pluriel(x.seule, 'commune') : ''}{x.seule && x.partagee ? ' + ' : ''}{x.partagee ? `${nombre(x.partagee)} partagée${x.partagee > 1 ? 's' : ''}` : ''}</small>{/if}
										{#if x.k !== 0}<button type="button" class="lien" aria-pressed={perimetre?.id === `porteur:${x.k}`} onclick={() => montrerPorteur(x.k)}>{perimetre?.id === `porteur:${x.k}` ? 'Effacer' : 'Souligner'}</button>{/if}
									</li>
								{/each}
								{#if I.aucune}<li><i class="case-absent" aria-hidden="true"></i><span><b>Aucune structure connue</b><small>aucun groupement ne la déclare dans le registre</small></span>{#if echelle !== 'commune'}<small class="num">{pluriel(I.aucune, 'commune')}</small>{/if}</li>{/if}
							</ul>
							{#if I.partagees}<p class="legende">{echelle === 'commune' ? 'Plusieurs structures couvrent la commune' : `${pluriel(I.partagees, 'commune')} relève${I.partagees > 1 ? 'nt' : ''} de plusieurs structures`} : le registre dit qu'elles la couvrent, souvent par l'intercommunalité qui en est membre, pas laquelle y agit.</p>{/if}
							{#if I.loi}<p class="legende">{echelle === 'commune' ? "D'après la loi" : `Pour ${pluriel(I.loi, 'commune')}, d'après la loi`} : aucun groupement ne la déclare dans le registre.</p>{/if}
							{#if I.incertaines}<p class="legende">Syndicat à la carte : le registre ne dit pas quels membres lui ont confié la compétence.</p>{/if}
							{#if I.transferts.length}
								<h4>Compétence confiée</h4>
								<ul class="competence__transferts">
									{#each I.transferts as [a, b] (`${a}-${b}`)}<li>{nomCourt(porteur(a)?.nom ?? '')} est membre de {nomCourt(porteur(b)?.nom ?? '')}, qui l'exerce pour ses communes.</li>{/each}
								</ul>
							{/if}
							{#if I.emboites.length}
								<h4>Structures emboîtées</h4>
								<ul class="competence__transferts">
									{#each I.emboites as [a, b] (`${a}-${b}`)}<li>{nomCourt(porteur(a)?.nom ?? '')} est membre de {nomCourt(porteur(b)?.nom ?? '')} ; toutes deux la déclarent, le registre ne dit pas qui fait quoi.</li>{/each}
								</ul>
							{/if}
						</section>
					{/if}
					{#if D}
						<section class="essentiel__bloc">
							<h4>Dans le département ({d.departement.nom})</h4>
							<p class="competence__departement">
								{#if D.structures}{pluriel(D.structures, 'structure')} l'exerce{D.structures > 1 ? 'nt' : ''}.{/if}
								{#if D.soi}{' '}{pluriel(D.soi, 'commune')} l'exerce{D.soi > 1 ? 'nt' : ''} elle{D.soi > 1 ? 's' : ''}-même{D.soi > 1 ? 's' : ''}.{/if}
								{#if D.partagees}{' '}{pluriel(D.partagees, 'commune')} relève{D.partagees > 1 ? 'nt' : ''} de plusieurs structures.{/if}
								{#if D.aucune}{' '}Pour {pluriel(D.aucune, 'commune')}, aucune structure n'est connue.{/if}
							</p>
							<p class="legende">Sur {pluriel(D.total, 'commune')}. Survoler la carte pour chaque commune ; l'onglet « Acteurs » donne la chaîne entière : qui décide, qui finance, qui contrôle.</p>
						</section>
					{/if}
					{#if competences?.methode}
						<details class="competence__methode">
							<summary>Comment la carte est lue</summary>
							{#each competences.methode as m, i (i)}<p class="legende">{m}</p>{/each}
						</details>
					{/if}
				{:else if question}
					<header class="essentiel__tete">
						<p class="surtitre">{mode.nom}</p>
						<h3 class="essentiel__question">{question.question}</h3>
					</header>
					{#if question.constats.length}
						<ol class="essentiel__constats">
							{#each question.constats as c (c.slug)}
								{@const def = ouverte === c.slug ? definitionDeSlug(c.slug) : null}
								<li class:active={c.slug === vueCouche?.slug}>
									<div class="essentiel__ligne">
										<button type="button" class="essentiel__couche" aria-pressed={c.slug === couche?.slug} title="Voir sur la carte" onclick={() => changerCouche(c.slug)}>
											{#if c.couleur}<i style:background={c.couleur} aria-hidden="true"></i>{/if}{c.titre}
										</button>
										<button type="button" class="salle__qmark" aria-expanded={ouverte === c.slug} aria-label="Définition et calcul : {c.titre}" onclick={() => { ouverte = ouverte === c.slug ? null : c.slug; ouvrirDefinitions(); }}>?</button>
									</div>
									<p class="essentiel__valeur num" class:etat={!c.connue} class:longue={(c.valeur ?? '').length > 36}>{c.valeur ?? (c.parCommune ? 'Publiée par commune seulement : la carte en donne le détail' : 'Pas de valeur publiée pour ce territoire')}</p>
									{#if c.lecture}<p class="essentiel__lecture">{c.lecture}</p>{/if}
									{#if c.position || c.echelles.length}
										<p class="essentiel__reperes">
											{#if c.position}<span class="essentiel__position">{c.position[0].toUpperCase() + c.position.slice(1)}</span>{/if}
											{#each c.echelles as e (e.niveau)}<span>{e.nom} : <b class="num">{e.texte}</b></span>{/each}
										</p>
									{/if}
									<small class="salle__source"><Provenance famille={fam(c.source)} familles={d.provenances?.familles} /> {[c.source, c.periode?.replace('-', ' à ')].filter(Boolean).join(' · ')}</small>
									{#if ouverte === c.slug}
										<div class="definition" role="note">
											{#if !definitions}<p>…</p>{:else}
												{#if def?.texte}<p>{def.texte}</p>{/if}
												{#if def?.calcul}<p><b>Calcul :</b> {def.calcul}</p>{/if}
												{#each def?.methode?.slice(1) ?? [] as m, k (k)}<p class="legende">{m}</p>{/each}
											{/if}
										</div>
									{/if}
								</li>
							{/each}
						</ol>
					{/if}
					{#if question.evolutions.length}
						<section class="essentiel__bloc">
							<h4>Dans le temps</h4>
							<ul class="essentiel__evolutions">
								{#each question.evolutions as e (e.id)}<li><span>{e.titre}</span><b class="num">{e.texte}</b><small class="salle__source">{e.source}</small>{#if e.points?.length > 2}{@render etincelle(e.points)}{/if}</li>{/each}
							</ul>
						</section>
					{/if}
					{#each question.graphiques ?? [] as g (g.id)}
						{#if ['ecarts', 'repartition', 'barres_annuelles', 'courbe', 'empilees'].includes(g.type) || (g.type === 'faits' && g.lecture)}
							<section class="essentiel__bloc essentiel__graphique">
								<h4>{g.titre}</h4>
								{#if g.lecture}<p class="essentiel__lecture">{g.lecture}</p>{/if}
								{#if g.type === 'ecarts'}<Ecarts vue={g} compact />{:else if g.type === 'barres_annuelles'}<BarresAnnuelles vue={g} compact />{:else if g.type === 'courbe'}<Courbe vue={g} compact />{:else if g.type === 'empilees'}<Empilees vue={g} compact />{:else if g.type === 'repartition'}<Repartition vue={g} />{:else if g.notes?.length}<p class="legende">{g.notes[0]}</p>{/if}
								<small class="salle__source">{[g.producteur, g.periode?.replace('-', ' à ')].filter(Boolean).join(' · ')}</small>
							</section>
						{/if}
					{/each}
					{#if rolesIci.length}
						<section class="essentiel__bloc">
							<h4>Sur la carte, pour cette question</h4>
							<ul class="essentiel__roles">
								{#each rolesIci as r (r.i)}
									<li>
										<button type="button" class="lien" onclick={() => ouvrirOnglet('lieux')}>{@render puceRole(r)}{r.role}</button>
										<b class="num">{r.pret ? nombre(r.ici) : '…'}</b>
									</li>
								{/each}
							</ul>
							<p class="legende">{echelle === 'commune' ? `À ${t.nom}` : `Sur le territoire de ${t.nom}`}. Chaque lieu a sa fiche : cliquer sur la carte ou dans l'onglet « Lieux ».</p>
						</section>
					{/if}
					<p class="legende essentiel__methode">
						Phrases composées par modèles à partir des valeurs publiées. « Moitié centrale » : la moitié des communes semblables (même taille, même type d'espace) dont la valeur est la plus proche du milieu ; aucune position ni aucun rang n'est publié.
						Lectures et questions : propositions du prototype, à valider.
					</p>
				{:else}
					<p class="salle__question">{mode.question}</p>
				{/if}
			{:else if volet === 'acteurs'}
				<header class="essentiel__tete">
					<p class="surtitre">Qui agit · {mode.nom}{!enCompetence && question?.nom ? ` · ${question.nom}` : ''}</p>
					<p class="legende">Cinq questions sur les acteurs du thème « {minusculeInitiale(mode.nom)} ». Chacune ouvre la fenêtre « Acteurs » : acteurs clés et rôles, organigramme, liens sourcés, circuits de décision.</p>
				</header>
				{#if perimetre}
					<p class="salle__perimetre">
						<span>Souligné sur la carte : {perimetre.nom}</span>
						<button type="button" class="lien" onclick={() => (perimetre = null)}>Effacer</button>
					</p>
				{/if}
				{#if !d.politiques}
					<p class="legende">Pas encore disponible pour ce territoire : le registre des groupements n'est pas chargé.</p>
				{:else if !chaines || !communActeurs || !chaines.reseau}
					<p class="legende">{chaines && communActeurs ? 'Pas encore disponible : le réseau des acteurs n’est pas publié pour ce territoire.' : 'Chargement des acteurs…'}</p>
				{:else}
					{@const r = resumeReseau(chaines, communActeurs, polActeurs)}
					{@const pol = chaines.politiques.find((p) => p.id === polActeurs)}
					{@const exercePol = (chaines.reseau.relations ?? []).filter((x) => x.type === 'exerce_pour' && x.vers === chaines.reseau.focal && x.politiques.includes(polActeurs))}
					{@const pivotIci = [...(pol?.carte?.exercent ?? pol?.carte?.pivots ?? []), ...(exercePol.some((x) => x.de === 'communes') ? ['communes'] : [])]}
					{@const autresIci = exercePol.filter((x) => !pivotIci.includes(x.de))}
					{@const circuitsIci = (chaines.reseau.circuits ?? []).map((c) => communActeurs.reseau?.circuits?.find((x) => x.id === c.id)).filter((c) => c && (!c.politiques || c.politiques.includes(polActeurs)))}
					<ol class="salle__porte">
						<li>
							<button type="button" onclick={() => ouvrirFenetre('intervient')}>
								<span class="num">1</span>
								<span><b>Qui intervient ?</b><small>{#if tableauActeurs}{plurielR(tableauActeurs.total, 'acteur')} du thème, dont {plurielR(tableauActeurs.cles.length, 'acteur clé', 'acteurs clés')} : institutions, services de l'État, guichets, professions, terrain, médias.{:else}{plurielR(r.acteurs, 'acteur')} relié{r.acteurs > 1 ? 's' : ''} au territoire : {phraseGroupes(r.parGroupe)}.{/if}</small></span>
								<i aria-hidden="true">→</i>
							</button>
						</li>
						<li>
							<button type="button" onclick={() => ouvrirFenetre('decide')}>
								<span class="num">2</span>
								<span><b>Qui peut décider de quoi ?</b><small>{pol?.resume ?? ''} Organigramme, compétences et assemblées, politique par politique.</small></span>
								<i aria-hidden="true">→</i>
							</button>
						</li>
						<li>
							<button type="button" onclick={() => ouvrirFenetre('liens')}>
								<span class="num">3</span>
								<span><b>Comment sont-ils liés ?</b><small>{plurielR(r.relations, 'relation')} de {plurielR(r.familles, 'famille')} : {plurielR(r.certitudes.registre ?? 0, 'inscrite', 'inscrites')} dans un registre, {plurielR(r.certitudes.droit ?? 0, 'prévue', 'prévues')} par la loi. Liens directs, acteurs clés, chemin institutionnel.</small></span>
								<i aria-hidden="true">→</i>
							</button>
						</li>
						<li>
							<button type="button" onclick={() => ouvrirFenetre('circuit')}>
								<span class="num">4</span>
								<span><b>Comment se prend une décision ?</b><small>{circuitsIci.length ? circuitsIci.map((c) => minusculeInitiale(c.titre)).join(' ; ') + '.' : 'Pas encore disponible pour le département.'}</small></span>
								<i aria-hidden="true">→</i>
							</button>
						</li>
						<li>
							<button type="button" onclick={() => ouvrirFenetre('sources')}>
								<span class="num">5</span>
								<span><b>Sur quoi s'appuyer ?</b><small>{plurielR(r.sources, 'source')} et la loi ; {phraseCertitudes(r.certitudes)}.</small></span>
								<i aria-hidden="true">→</i>
							</button>
						</li>
					</ol>
					{#if tableauActeurs?.cles.length}
						<section class="salle__cles-theme" aria-labelledby="salle-cles-theme">
							<h3 class="salle__titre" id="salle-cles-theme">Acteurs clés du thème</h3>
							<ul>
								{#each tableauActeurs.cles.slice(0, 6) as c (c.id)}
									<li>
										<button type="button" onclick={() => ouvrirFenetre('intervient')}>
											{#if c.blason}<img class="salle__blason" src={resolve('/blasons/[code].png', { code: c.blason.code })} alt="" width="30" height="30" loading="lazy" decoding="async" title="Blason : {c.blason.auteur}, {c.blason.licence} (Wikimedia Commons)" />{:else}{@render maquette({ kind: 'organisme', ...c.avatar }, 30, 30)}{/if}
											<span><b>{c.nom}</b><small>{c.cle}</small></span>
										</button>
									</li>
								{/each}
							</ul>
							{#if tableauActeurs.cles.length > 6}<p class="legende">Et {plurielR(tableauActeurs.cles.length - 6, 'autre')}, dans la fenêtre.</p>{/if}
						</section>
					{/if}
					<button type="button" class="at-btn at-btn--principal salle__ouvrir-acteurs" onclick={() => ouvrirFenetre('intervient')}>Ouvrir la fenêtre « Acteurs »</button>
					<section class="salle__acteurs">
						<h3 class="salle__titre">Qui exerce « {communActeurs.politiques?.[polActeurs]?.pivot ?? ''} » ici</h3>
						<ul class="salle__exercent">
							{#each pivotIci as a (a)}
								{@const c = a === chaines.reseau.focal || a === 'communes' || (pol?.carte?.loi ?? []).includes(a) ? 'droit' : (pol?.carte?.emboites ?? []).some((e) => e.includes(a)) ? 'incertain' : 'registre'}
								<li><b>{a === chaines.reseau.focal ? `${t.nom} elle-même` : (chaines.acteurs[a]?.nom ?? communActeurs.acteurs[a]?.nom ?? a)}</b><small title={communActeurs.reseau?.certitudes?.[c]?.explication}>{SIGNE_CERTITUDE[c]} {communActeurs.reseau?.certitudes?.[c]?.libelle}</small></li>
							{:else}
								<li><small>{pol?.resume ?? 'Aucune structure connue.'}</small></li>
							{/each}
						</ul>
						{#if autresIci.length}
							<p class="legende">Exercent aussi une autre compétence de cette politique : {autresIci.slice(0, 5).map((x) => chaines.acteurs[x.de]?.nom ?? communActeurs.acteurs[x.de]?.nom ?? x.de).join(', ')}{autresIci.length > 5 ? ` et ${plurielR(autresIci.length - 5, 'autre structure', 'autres structures')}` : ''}. Le détail est dans la fenêtre.</p>
						{/if}
					</section>
				{/if}
			{:else if volet === 'lieux'}
				{#if lieuChoisi}
					{@const p = lieuChoisi}
					{@const f = fiche}
					{@const src = sourceDe(p)}
					{@const autres = themesDe(p).filter((x) => x !== theme && C.dimensions.some((m) => m.id === x))}
					{@const e = parCode.get(p.c)?.e}
					<button type="button" class="salle__retour" onclick={() => { lieuChoisi = null; perimetre = null; }}>← Les lieux de la question</button>
					<article class="fenetre" aria-labelledby="fenetre-titre">
						<header class="fenetre__tete {p.kind === 'monument' ? `toit-${toit(p.p)}` : `fam-${p.famille}`}">
							<div class="fenetre__maquette">{@render maquette(p, 112, 112)}</div>
							<div class="fenetre__titres">
								<p class="fenetre__famille">{nomFamille(p.famille)}{#if p.kind !== 'monument'} · {R?.formes?.[p.forme]}{/if}</p>
								<h3 id="fenetre-titre">{p.n}</h3>
								{#if p.e}<p class="fenetre__enseigne">Enseigne : {p.e}</p>{/if}
								{#if f?.sigle}<p class="fenetre__enseigne">{f.sigle}</p>{/if}
								<p class="fenetre__ou">{@render lienCommune(p.c)}</p>
							</div>
						</header>

						{#if p.kind === 'monument'}
							{@const ph = photos?.mentions?.[p.id]}
							{#if ph}
								{@const [nomLicence, adresseLicence] = photos.licences[ph[1]]}
								<figure class="salle__photo">
									<img src={resolve('/photos/[ref].jpg', { ref: p.id })} alt={p.n} width="480" height="320" loading="lazy" decoding="async" />
									<figcaption>
										Photo : {ph[0]} ·
										{#if adresseLicence}<a href={adresseLicence} rel="license external noopener">{nomLicence}</a>{:else}{nomLicence}{/if}
										· <a href={ph[2].startsWith('http') ? ph[2] : photos.page + ph[2]} rel="external noopener">Wikimedia Commons</a>
									</figcaption>
								</figure>
							{/if}
						{/if}

						<section class="fenetre__bloc fenetre__pourquoi">
							<h4>Pourquoi ce lieu{question ? ` pour « ${question.nom} »` : ''}</h4>
							{#if p.role !== undefined && roles[p.role]}<p class="fenetre__role"><b>{roles[p.role].role}</b> · {roles[p.role].pourquoi}</p>{/if}
							<p>{p.kind === 'monument' ? (R?.patrimoine?.mission ?? libelleLieu(p)) : missionDe(p)}</p>
							{#if p.kind === 'monument'}
								<p class="legende">{libelleLieu(p)}{p.maj ? ` · notice mise à jour le ${date(p.maj)}` : ''}</p>
								<p><a class="fenetre__lien" href={lienNotice(p)} rel="external noopener">Notice sur la plateforme du patrimoine (POP)</a></p>
							{:else if src}
								<p class="salle__source"><Provenance famille={fam(src.producteur)} familles={d.provenances?.familles} /> {src.producteur}, {src.nom}{src.acquis_le ? `, fichier du ${date(src.acquis_le)}` : ''}</p>
							{/if}
							{#if autres.length}
								<p class="fenetre__themes"><span>Se lit aussi dans</span>{#each autres as x (x)}<button type="button" onclick={() => changerMode(x)}>{C.dimensions.find((m) => m.id === x)?.nom}</button>{/each}</p>
							{/if}
						</section>

						{#if p.kind === 'organisme'}
							<section class="fenetre__bloc">
								<h4>Jusqu'où il agit</h4>
								<p class="fenetre__ressort">{@render socleGlyphe(p.socle)}<span><b>{R?.ressorts?.[p.ressort]?.nom}</b>{#if perimetreChoisi}<br />{perimetreChoisi.texte}{/if}</span></p>
								{#if !f}<p class="legende">Chargement de la fiche…</p>{/if}
								{#if perimetreChoisi?.codes}
									<button type="button" class="fenetre__action" aria-pressed={perimetre?.id === p.id} onclick={() => (perimetre?.id === p.id ? (perimetre = null) : montrerPerimetre({ id: p.id, nom: p.n, codes: perimetreChoisi.codes }))}>
										{perimetre?.id === p.id ? 'Effacer le périmètre de la carte' : 'Montrer le périmètre sur la carte'}
									</button>
									{#if perimetreChoisi.codes.length > 1 && perimetreChoisi.codes.length <= 120}
										<details class="fenetre__communes">
											<summary>Les {perimetreChoisi.codes.length} communes</summary>
											<p>{perimetreChoisi.codes.map((c) => parCode.get(c)?.n).filter(Boolean).sort(tri.compare).join(', ')}</p>
										</details>
									{/if}
								{/if}
							</section>
							{#if f}
								<section class="fenetre__bloc">
									<h4>Accueil du public</h4>
									<dl class="fenetre__dl">
										{#if f.adresse}<div><dt>Adresse</dt><dd>{f.adresse}</dd></div>{/if}
										<div><dt>Horaires</dt><dd>{#if f.horaires?.length}<ul>{#each f.horaires as h, i (i)}<li>{h}</li>{/each}</ul>{:else}<span class="etat">Non publiés dans l'annuaire</span>{/if}</dd></div>
										{#if f.telephone}<div><dt>Téléphone</dt><dd><a href="tel:{f.telephone.replace(/\s/g, '')}">{f.telephone}</a></dd></div>{/if}
										{#if f.site}<div><dt>Site</dt><dd><a href={f.site} rel="external noopener">{f.site.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')}</a></dd></div>{/if}
									</dl>
									{#if f.fiche}<p><a class="fenetre__lien" href={f.fiche} rel="external noopener">Fiche complète sur l'annuaire de Service-public.fr</a></p>{/if}
								</section>
								{#if f.parent || f.services?.length}
									<section class="fenetre__bloc">
										<h4>Rattachement</h4>
										{#if f.parent}<p>Service de <a href={f.parent.fiche} rel="external noopener">{f.parent.nom}</a>.</p>{/if}
										{#if f.services?.length}
											<p>Ses services, selon l'annuaire :</p>
											<ul class="fenetre__liste">{#each f.services as x, i (i)}<li><a href={x.fiche} rel="external noopener">{x.nom}</a></li>{/each}</ul>
										{/if}
									</section>
								{/if}
							{/if}
						{:else if p.kind === 'employeur'}
							<section class="fenetre__bloc">
								<h4>L'établissement</h4>
								<dl class="fenetre__dl">
									<div><dt>Activité</dt><dd>{activiteDe(p) ?? 'Non retrouvée dans la nomenclature chargée'} <small class="num">{p.a}</small></dd></div>
									{#if f}
										<div><dt>Statut</dt><dd>{f.siege ? "Siège de l'entreprise ou de l'organisme" : 'Établissement secondaire'}</dd></div>
										{#if f.creation}<div><dt>Créé le</dt><dd>{date(f.creation)}</dd></div>{/if}
										<div><dt>Effectif salarié</dt><dd>{#if f.effectif}{f.effectif}{f.effectif_annee ? ` (${f.effectif_annee})` : ''}{:else}<span class="etat">Tranche non publiée par le répertoire</span>{/if}</dd></div>
									{/if}
								</dl>
								{#if !f}<p class="legende">Chargement de la fiche…</p>{/if}
							</section>
							{#if f}
								<section class="fenetre__bloc">
									<h4>L'entreprise ou l'organisme</h4>
									<dl class="fenetre__dl">
										{#if f.categorie_juridique}<div><dt>Forme juridique</dt><dd>{f.categorie_juridique}</dd></div>{/if}
										{#if f.categorie_entreprise}<div><dt>Catégorie</dt><dd>{f.categorie_entreprise}</dd></div>{/if}
										<div><dt>Économie sociale et solidaire</dt><dd>{f.ess ? 'Oui, selon le répertoire' : 'Non indiquée par le répertoire'}</dd></div>
									</dl>
									<p><a class="fenetre__lien" href={f.lien} rel="external noopener">Fiche sur l'Annuaire des entreprises</a></p>
								</section>
								<section class="fenetre__bloc">
									<h4>Marchés publics remportés</h4>
									{#if f.marches}
										{@const n = f.marches.nombre}
										<p>{n} marché{n > 1 ? 's' : ''} public{n > 1 ? 's' : ''} attribué{n > 1 ? 's' : ''} à cet établissement dans les données essentielles chargées{n > f.marches.derniers.length ? ` ; les ${f.marches.derniers.length} plus récents :` : ' :'}</p>
										<ul class="fenetre__marches">
											{#each f.marches.derniers as m, i (i)}<li><b>{m.objet ?? 'Objet non publié'}</b><small>{[m.acheteur ?? 'acheteur non retrouvé dans le répertoire', m.date ? date(m.date) : null, m.montant ? `${nombre(m.montant)} €` : null].filter(Boolean).join(' · ')}</small></li>{/each}
										</ul>
									{:else}
										<p class="legende">Aucun marché public attribué à cet établissement (son SIRET) dans les données essentielles chargées.</p>
									{/if}
								</section>
							{/if}
						{:else if p.kind === 'gare'}
							<section class="fenetre__bloc">
								<h4>Desserte</h4>
								{#if f}
									{#if f.modes?.length}<p>{f.modes.join(', ')}</p>{/if}
									{#if f.lignes?.length}
										<ul class="fenetre__liste">{#each f.lignes as l, i (i)}<li><b class="num">{l.numero}</b> {l.nom}</li>{/each}</ul>
									{:else}<p class="legende">Aucune ligne nommée dans les horaires publiés.</p>{/if}
									{#if f.reseau}<p class="salle__source">{f.reseau}{f.periode ? `, horaires valables ${f.periode}` : ''}</p>{/if}
								{:else}<p class="legende">Chargement de la fiche…</p>{/if}
							</section>
						{/if}

						{#if couchesFenetre.length}
							<section class="fenetre__bloc">
								<h4>Le thème autour de ce lieu</h4>
								<table class="fenetre__echelles">
									<thead>
										<tr><th scope="col"><span class="sr-only">Indicateur</span></th><th scope="col">{parCode.get(p.c)?.n ?? 'Commune'}</th><th scope="col">{e ? court(nomEpci.get(e)?.n ?? '') : 'Intercommunalité'}</th><th scope="col">{d.departement.nom}</th></tr>
									</thead>
									<tbody>
										{#each couchesFenetre as c (c.slug)}
											{@const k = couches[c.slug]}
											<tr>
												<th scope="row"><button type="button" class="lien" aria-pressed={vueCouche?.slug === c.slug} title="Voir sur la carte" onclick={() => changerCouche(c.slug)}>{c.titre}</button>{#if c.unite}<small>{c.unite}</small>{/if}</th>
												<td class="num">{k ? (k.valeurs?.[p.c]?.t ?? k.valeurs?.[p.c]?.m ?? '—') : '…'}</td>
												<td class="num">{k ? (k.epci ? (k.epci.valeurs?.[e]?.t ?? k.epci.valeurs?.[e]?.m ?? 'non disponible') : '—') : '…'}</td>
												<td class="num">{k ? (k.departement ? (k.departement.t ?? k.departement.m ?? 'non disponible') : '—') : '…'}</td>
											</tr>
										{/each}
									</tbody>
								</table>
								<p class="salle__source">{[...new Set(couchesFenetre.map((c) => [couches[c.slug]?.source, (couches[c.slug]?.periode ?? c.periode)?.replace('-', ' à ')].filter(Boolean).join(', ')).filter(Boolean))].join(' ; ')}</p>
								<p class="legende">Les premières couches du thème, pour la commune du lieu, son intercommunalité et le département : trois échelles emboîtées, sans position ni rang.</p>
								{#if couchesFenetre.some((c) => couches[c.slug] && (!couches[c.slug].epci || !couches[c.slug].departement))}
									<p class="legende">« — » : la couche n'est publiée que par commune ; le prototype ne recalcule pas sa valeur pour l'intercommunalité ni pour le département.</p>
								{/if}
							</section>
						{/if}

						{#if voisins.length}
							<section class="fenetre__bloc">
								<h4>{p.kind === 'employeur' ? 'Même activité, au plus près' : 'Du même type, au plus près'}</h4>
								<ul class="fenetre__voisins">
									{#each voisins as v (v.p.id)}
										<li><button type="button" onclick={() => choisirLieu(v.p)}>{@render maquette(v.p, 30, 30)}<span>{v.p.n}<small>{parCode.get(v.p.c)?.n} · {formaterNombre(v.km, 1)} km à vol d'oiseau</small></span></button></li>
									{/each}
								</ul>
							</section>
						{/if}
					</article>
				{:else}
					<header class="salle__lieux-tete">
						<p class="surtitre">Lieux · {question?.nom ?? mode.nom}</p>
						<p class="salle__question">{question?.question ?? mode.question}</p>
					</header>
					<p class="salle__lieux-compte">
						<span class="legende">Les lieux qui répondent à cette question, rangés selon leur rôle {echelle === 'commune' ? `à ${t.nom}` : `sur le territoire de ${t.nom}`}. Cliquer un lieu, ici ou sur la carte, pour ouvrir sa fiche.</span>
					</p>
					{#each rolesIci as r (r.i)}
						{@const n = montres[r.i] ?? MONTRES}
						{@const groupes = couper(rangerRole(r.itemsIci), n)}
						<section class="salle__groupe">
							<h3 class="salle__groupe-titre">{@render puceRole(r)}<span>{r.role}</span><small class="num">{r.pret ? nombre(r.ici) : '…'}</small></h3>
							<p class="legende">{r.pourquoi}{echelle !== 'departement' && r.charge && r.items.length ? ` Dans le département : ${nombre(r.items.length)}${r.zones ? ' lieux, sans compter les zones' : ''}.` : ''}</p>
							{#if !r.charge}<p class="legende">Chargement…</p>{/if}
							{#each groupes as g (g.id)}
								{#if g.titre}<h4 class="salle__tranche">{g.titre}<small class="num">{nombre(g.total)}</small></h4>{/if}
								<ul class="salle__lieux-liste">
									{#each g.items as l (l.id)}
										<li>
											<button type="button" onclick={() => choisirLieu(l)}>
												{@render maquette(l, 30, 30)}
												<span>{l.n}<small>{echelle === 'commune' ? '' : `${parCode.get(l.c)?.n ?? ''} · `}{sousTitre(l)}</small></span>
											</button>
										</li>
									{/each}
								</ul>
							{/each}
							{#if r.itemsIci.length > n}<button type="button" class="at-btn at-btn--discret" onclick={() => (montres = { ...montres, [r.i]: n + 60 })}>Voir {Math.min(60, r.itemsIci.length - n)} de plus, sur {nombre(r.itemsIci.length)}</button>{/if}
							{#if r.zonesIci.length}
								<ul class="salle__zones">
									{#each r.zonesIci.slice().sort((a, b) => tri.compare(parCode.get(a.c)?.n ?? '', parCode.get(b.c)?.n ?? '') || tri.compare(a.n || a.nature, b.n || b.nature)).slice(0, montres[`z${r.i}`] ?? MONTRES) as z (z.id)}
										<li>
											<button type="button" onclick={() => montrerZone(z)}>
												<i class="salle__puce salle__puce--zone" aria-hidden="true"></i>
												<span>{z.n || z.nature}<small>{echelle === 'commune' ? '' : `${parCode.get(z.c)?.n ?? ''} · `}{z.nature}{z.ha >= 0.1 ? ` · ${formaterNombre(z.ha, z.ha < 10 ? 1 : 0)} ha` : ''}</small></span>
											</button>
										</li>
									{/each}
								</ul>
								{#if r.zonesIci.length > (montres[`z${r.i}`] ?? MONTRES)}<button type="button" class="at-btn at-btn--discret" onclick={() => (montres = { ...montres, [`z${r.i}`]: (montres[`z${r.i}`] ?? MONTRES) + 60 })}>Voir plus de zones, sur {nombre(r.zonesIci.length)}</button>{/if}
							{:else if r.zones && echelle === 'departement'}
								<p class="legende">Les zones se lisent sur la carte, en s'approchant d'une commune.</p>
							{/if}
							{#if r.pret && !r.ici}<p class="legende">Aucun dans les sources chargées.</p>{/if}
						</section>
					{/each}
					{#if ailleurs.length}
						<section class="salle__ailleurs">
							<h3 class="salle__titre">Compétents ici, installés ailleurs</h3>
							<p class="legende">Organismes du thème dont le ressort couvre {t.nom} : d'après les communes que l'annuaire leur rattache, ou d'après leur ressort (intercommunalité, arrondissement, département). Un ressort que l'annuaire ne publie pas n'est pas deviné.</p>
							{#each ailleurs as g (g.id)}
								<h4 class="salle__groupe-titre salle__groupe-titre--petit"><i class="salle__puce fam-{g.id}" aria-hidden="true"></i><span>{g.nom}</span><small class="num">{g.items.length}</small></h4>
								<ul class="salle__lieux-liste">
									{#each g.items as l (l.id)}
										<li><button type="button" onclick={() => choisirLieu(l)}>{@render maquette(l, 30, 30)}<span>{l.n}<small>{parCode.get(l.c)?.n} · {R?.ressorts?.[l.ressort]?.nom?.toLowerCase()}{l.servies ? ` (${l.servies.length} communes)` : ''}</small></span></button></li>
									{/each}
								</ul>
							{/each}
						</section>
					{/if}

					{#if R}
						{@const bo = R.bilan.organismes ?? {}}
						{@const be = R.bilan.employeurs ?? {}}
						<details class="salle__pourquoi">
							<summary>Pourquoi ces lieux, et pas d'autres</summary>
							<p>Un lieu entre dans une question quand son rôle y répond : les rôles de chaque question, les types d'organismes, les activités et tailles d'établissements et les natures de zones qu'ils retiennent forment un registre proposé par le prototype, à valider. La forme, la famille et le ressort de chaque type de lieu viennent du registre des acteurs de la carte.</p>
							<p>
								<b>Organismes publics</b> : annuaire de l'administration, {nombre(bo.places ?? 0)} posés à leur adresse.
								{nombre(Object.values(bo.types_hors_registre ?? {}).reduce((a, b) => a + b, 0))} organismes d'autres types ne sont pas encore rattachés à un thème ;
								{nombre((bo.hors_commune ?? 0) + (bo.sans_coordonnees ?? 0) + (bo.hors_departement ?? 0))} ne sont pas posés (position absente ou hors de leur commune déclarée).
							</p>
							<p>
								<b>Employeurs</b> : établissements employeurs des personnes morales, d'après le répertoire SIRENE, jamais les entrepreneurs individuels ni les unités à diffusion restreinte. {nombre(be.places ?? 0)} posés ; {nombre(be.sans_coordonnees ?? 0)} sans position publiée par l'INSEE.
								Sur la carte, vus de loin, ceux d'au moins {nombre(SALARIES[S.loin])} salariés ; à l'échelle des communes, ceux d'au moins {nombre(SALARIES[S.communes])} ; à l'échelle des rues, ceux d'au moins {nombre(SALARIES[S.rues])}. La liste ci-dessus donne tous ceux de la question.
							</p>
							<p><b>Gares</b> : horaires publiés par la SNCF sur transport.data.gouv.fr, {nombre(R.bilan.gares ?? 0)} gares du département.</p>
							{#if plan}<p><b>Zones</b> : zones d'activité ou d'intérêt de la BD TOPO de l'IGN (zones industrielles, hôpitaux, établissements d'enseignement, stations d'épuration…), tracées sur le plan en s'approchant ; chaque question ne retient que les natures qui la concernent.</p>{/if}
							<p>Chaque position est contrôlée contre la commune déclarée, à {R.tolerance_m} m près. Les pictogrammes disent la nature du lieu, jamais le bâtiment réel.</p>
						</details>
					{/if}
					<p class="salle__source">
						{#each [...sourcesTheme, ...(patrimoineIci ? (d.patrimoine?.sources ?? lieux?.sources ?? []) : [])] as src, i (i)}{i ? ' ; ' : ''}{src.producteur}, {src.nom}{src.acquis_le ? `, fichier du ${date(src.acquis_le)}` : ''}{/each}.
					</p>
					{#if !R && !tousLieux.length && d.patrimoine?.lieux?.length}
						<ul class="salle__lieux-liste">
							{#each d.patrimoine.lieux as l (l.id)}<li><a href={l.lien} rel="external noopener">{l.nom}</a> <small class="legende">{l.type_libelle} · {l.protection}{l.siecle ? ` · ${l.siecle}` : ''}</small></li>{/each}
						</ul>
					{/if}
				{/if}
			{/if}
		</div>
	</aside>
</section>

<style>
	/* Styles de la carte d'accueil : propres au composant, hors de la feuille commune (poids des autres pages, H2). */
.salle {
	--salle-neutre: #e8e4da;
	/* Qui tient la compétence : quatre teintes validées pour la vision des couleurs (toutes paires confondues) ;
	   la commune elle-même en hachure d'encre ; les communes partagées en gris, plus soutenu avec leur nombre. */
	--salle-porteur-0: #2a78d6;
	--salle-porteur-1: #eb6834;
	--salle-porteur-2: #1baf7a;
	--salle-porteur-3: #cdb000;
	--salle-porteur-soi: #5f6b78;
	--salle-porteur-soi-fond: #f4f1ea;
	/* Gris froids : distincts du fond de plan, qui est chaud, et des quatre teintes des structures. */
	--salle-plusieurs-2: #c3c9d0;
	--salle-plusieurs-3: #a6aeb8;
	--salle-plusieurs-4: #88919c;
	--mur: #f2ece0;
	--mur-ombre: #d6cab5;
	--mur-haut: #fbf8f1;
	--toit: #8a8f99;
	--toit-ombre: #6b717c;
	display: grid;
	/* Le panneau prend environ un tiers de la largeur : de quoi lire sans serrer. */
	grid-template-columns: 210px minmax(0, 1fr) clamp(400px, 32%, 560px);
	/* Plus large que la colonne de texte de la page : la carte et son panneau occupent l'écran, jusqu'à 1 760 px. */
	width: min(1760px, 100vw - 48px);
	height: clamp(560px, 82vh, 940px);
	margin: 0 0 36px calc(50% - min(880px, 50vw - 24px));
	border: 1px solid var(--filet);
	border-radius: var(--rayon-l);
	background: var(--surface);
	box-shadow: 0 1px 2px rgba(20, 33, 61, 0.05), 0 12px 32px rgba(20, 33, 61, 0.06);
	overflow: hidden;
}
.toit-classe {
	--toit: var(--terre);
	--toit-ombre: #8c3d20;
}
.toit-inscrit {
	--toit: #5f708a;
	--toit-ombre: #44516a;
}
.toit-musee {
	--toit: var(--action);
	--toit-ombre: #163a6b;
	--mur: #eef2f8;
	--mur-ombre: #c9d4e4;
}

/* Bandeau de situation : une jauge par grand thème, au-dessus de la carte et du panneau. */
.salle {
	position: relative;
}
.salle.avec-bandeau {
	grid-template-rows: auto minmax(0, 1fr);
}
.salle__bandeau {
	grid-column: 1 / -1;
	display: grid;
	grid-auto-flow: column;
	grid-auto-columns: minmax(150px, 1fr);
	overflow-x: auto;
	scrollbar-width: thin;
	border-bottom: 1px solid var(--filet);
	background: var(--papier);
}
.jauge {
	display: flex;
	flex-direction: column;
	gap: 1px;
	min-width: 0;
	padding: 6px 10px 6px;
	border: 0;
	border-right: 1px solid var(--filet);
	background: transparent;
	color: var(--encre);
	font: 12px/1.3 var(--font-sans);
	text-align: left;
	cursor: pointer;
	transition: background 0.15s;
}
.jauge:last-child {
	border-right: 0;
}
.jauge:hover {
	background: var(--surface-sourde);
}
.jauge[aria-pressed='true'] {
	background: var(--surface);
	box-shadow: inset 0 -3px 0 var(--encre);
}
.jauge:focus-visible {
	outline: 2px solid var(--action);
	outline-offset: -2px;
}
.jauge__theme,
.jauge__valeur,
.jauge__libelle,
.jauge__repere {
	white-space: nowrap;
	overflow: hidden;
	text-overflow: ellipsis;
}
.jauge__theme {
	display: flex;
	align-items: center;
	gap: 6px;
	font-size: 10.5px;
	font-weight: 700;
	letter-spacing: 0.05em;
	text-transform: uppercase;
	color: var(--encre-3);
}
.jauge__theme kbd {
	flex: none;
	display: grid;
	place-items: center;
	width: 15px;
	height: 15px;
	border: 1px solid var(--filet);
	border-radius: 3px;
	background: var(--surface);
	font: 600 9.5px/1 var(--font-sans);
}
.jauge__valeur {
	font: 400 12px/1.3 var(--font-sans);
	color: var(--encre-2);
}
.jauge__valeur b {
	font-size: 15px;
	font-weight: 700;
	font-variant-numeric: tabular-nums;
	color: var(--encre);
}
.jauge__valeur small {
	font-size: 11.5px;
}
.jauge__valeur.absente {
	font-size: 12.5px;
	font-weight: 500;
	font-style: italic;
	color: var(--encre-3);
}
.jauge__bande {
	display: block;
	width: 100%;
	height: 8px;
	margin: 2px 0 1px;
}
.jauge__bande .fond {
	fill: var(--filet);
}
.jauge__bande .moitie {
	fill: #c9c2b4;
}
.jauge__bande .mediane {
	fill: var(--encre-3);
}
.jauge__bande .ici {
	fill: var(--encre);
}
.jauge__repere,
.jauge__libelle {
	font-size: 11.5px;
	color: var(--encre-3);
}
.jauge__repere {
	color: var(--encre-2);
}
.jauge__libelle i {
	font-style: normal;
	font-size: 9px;
}

/* Explication d'une jauge : une bulle sombre, épinglable ; ses termes soulignés ouvrent une seconde bulle. */
.salle__bulle {
	position: absolute;
	z-index: 50;
	max-height: calc(100% - 110px);
	overflow: auto;
	padding: 10px 12px 12px;
	border-radius: var(--rayon-m);
	background: #1d2733;
	color: #e6eaee;
	font: 12.5px/1.45 var(--font-sans);
	box-shadow: 0 12px 30px rgba(10, 18, 30, 0.3);
}
.salle__bulle.epinglee {
	outline: 2px solid #f3c46b;
}
.salle__bulle p {
	margin: 0 0 4px;
}
.salle__bulle ul {
	margin: 0 0 4px;
	padding-left: 16px;
}
.salle__bulle li {
	margin: 0 0 2px;
}
.salle__bulle--sous {
	z-index: 51;
	width: 270px;
	background: #2b3a4d;
	outline: 1px solid #f3c46b;
}
.bulle__tete {
	display: flex;
	align-items: center;
	gap: 6px;
	margin-bottom: 2px;
}
.salle__bulle .bulle__theme {
	flex: 1;
	margin: 0;
	font-size: 10.5px;
	font-weight: 700;
	letter-spacing: 0.07em;
	text-transform: uppercase;
	color: #aab6c3;
}
.bulle__epingle,
.bulle__fermer {
	border: 1px solid rgba(255, 255, 255, 0.28);
	border-radius: var(--rayon-s);
	background: transparent;
	color: #e6eaee;
	font: 600 11px/1.6 var(--font-sans);
	padding: 0 7px;
	cursor: pointer;
}
.bulle__fermer {
	font-size: 14px;
	line-height: 1.3;
}
.bulle__epingle[aria-pressed='true'] {
	border-color: #f3c46b;
	background: #f3c46b;
	color: #1d2733;
}
.salle__bulle .bulle__titre {
	font: 600 16px/1.25 var(--font-serif);
	color: #fff;
}
.bulle__titre span {
	font: 400 12px var(--font-sans);
	color: #aab6c3;
}
.salle__bulle .bulle__phrase {
	color: #fff;
}
.salle__bulle .bulle__k {
	margin: 9px 0 2px;
	font-size: 10.5px;
	font-weight: 700;
	letter-spacing: 0.07em;
	text-transform: uppercase;
	color: #aab6c3;
}
.bulle__terme {
	padding: 0;
	border: 0;
	background: none;
	color: #fff;
	font: inherit;
	text-decoration: underline dotted #f3c46b;
	text-decoration-thickness: 2px;
	text-underline-offset: 3px;
	cursor: help;
}
.bulle__terme[aria-expanded='true'] {
	color: #f3c46b;
}
.bulle__lien {
	display: inline-block;
	margin-top: 8px;
	color: #f3c46b;
	font-weight: 600;
}
.salle__theme-ouvert {
	margin: 0 6px 6px;
	font: 600 17px/1.2 var(--font-serif);
	color: var(--encre);
}

/* Colonne des modes */
.salle__modes {
	display: flex;
	flex-direction: column;
	gap: 6px;
	min-height: 0;
	padding: 14px 10px 12px;
	overflow-y: auto;
	background: var(--papier);
	border-right: 1px solid var(--filet);
}
.salle__rubrique {
	margin: 0 6px 4px;
	font-size: 11.5px;
	font-weight: 700;
	letter-spacing: 0.08em;
	text-transform: uppercase;
	color: var(--encre-3);
}
.salle__modes > ul,
.salle__couches {
	margin: 0;
	padding: 0;
	list-style: none;
}
.salle__mode {
	display: flex;
	align-items: center;
	gap: 10px;
	width: 100%;
	min-height: 38px;
	padding: 6px 8px;
	border: 0;
	border-radius: var(--rayon-m);
	background: transparent;
	color: var(--encre);
	font: 600 14px/1.2 var(--font-sans);
	text-align: left;
	cursor: pointer;
	transition: background 0.15s;
}
.salle__mode:hover {
	background: var(--surface-sourde);
}
.salle__mode kbd {
	flex: none;
	display: grid;
	place-items: center;
	width: 20px;
	height: 20px;
	border: 1px solid var(--filet);
	border-radius: 4px;
	background: var(--surface);
	font: 600 11px/1 var(--font-sans);
	color: var(--encre-3);
}
.salle__mode[aria-pressed='true'] {
	background: var(--encre);
	color: var(--surface);
}
.salle__mode[aria-pressed='true'] kbd {
	border-color: transparent;
	background: rgba(255, 255, 255, 0.14);
	color: var(--surface);
}
.salle__couches {
	margin: 4px 0 8px 18px;
	border-left: 1px solid var(--filet);
}
.salle__couches button {
	display: flex;
	align-items: flex-start;
	gap: 7px;
	width: 100%;
	padding: 5px 6px 5px 10px;
	border: 0;
	background: none;
	color: var(--encre-2);
	font: 400 13px/1.3 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.salle__couches button:hover {
	color: var(--encre);
}
.salle__couches button[aria-pressed='true'] {
	margin-left: -1px;
	border-left: 2px solid var(--terre);
	color: var(--encre);
	font-weight: 600;
}
/* Questions d'un thème : la question choisie ouvre ses couches ; toutes les couches restent repliées dessous. */
.salle__bouton-calques {
	display: none;
}
.salle__questions {
	margin: 4px 0 4px 10px;
	padding: 0;
	list-style: none;
}
.salle__question-bouton {
	display: block;
	width: 100%;
	padding: 6px 8px 6px 10px;
	border: 0;
	border-left: 2px solid transparent;
	background: none;
	color: var(--encre-2);
	font: 500 13.5px/1.3 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.salle__question-bouton:hover {
	color: var(--encre);
	background: var(--surface-sourde);
}
.salle__question-bouton[aria-pressed='true'] {
	border-left-color: var(--terre);
	color: var(--encre);
	font-weight: 700;
	background: var(--surface);
}
.salle__questions .salle__couches {
	margin: 2px 0 6px 12px;
}
.salle__questions .salle__couches button {
	font-size: 12.5px;
}
.salle__toutes {
	margin: 2px 0 8px 10px;
}
.salle__toutes summary {
	padding: 4px 8px;
	color: var(--encre-3);
	font: 500 12px/1.3 var(--font-sans);
	cursor: pointer;
}
.salle__toutes summary small {
	margin-left: 4px;
}
.salle__puce--zone,
.salle__puce.salle__puce--zone {
	display: inline-block;
	width: 11px;
	height: 11px;
	border: 1.5px solid #7a4fa3;
	border-radius: 2px;
	background: repeating-linear-gradient(45deg, rgba(122, 79, 163, 0.45) 0 2px, rgba(122, 79, 163, 0.08) 2px 5px);
}

/* Plan (BD TOPO) : traits d'épaisseur fixe à l'écran, sous les lieux et les noms. */
.plan {
	pointer-events: none;
}
.plan path {
	fill: none;
	vector-effect: non-scaling-stroke;
	stroke-linecap: round;
	stroke-linejoin: round;
}
.plan .plan__lac {
	fill: #cfe1ee;
	stroke: #9fc2dc;
	stroke-width: 0.6;
}
.plan__riviere {
	stroke: #7fb0d4;
	stroke-width: 1.6;
}
.plan--detaille .plan__riviere {
	stroke-width: 2.6;
}
.plan__ruisseau {
	stroke: #93bddb;
	stroke-width: 1.1;
}
/* Fond de ville : des teintes pâles par catégorie de zone, sans contour appuyé. */
.plan .plan__fond {
	stroke: none;
	fill: rgba(120, 112, 96, 0.1);
}
.plan .plan__fond--sante {
	fill: rgba(196, 92, 110, 0.16);
}
.plan .plan__fond--enseignement {
	fill: rgba(204, 160, 52, 0.18);
}
.plan .plan__fond--sport,
.plan .plan__fond--culture {
	fill: rgba(92, 150, 84, 0.18);
}
.plan .plan__fond--industrie {
	fill: rgba(124, 108, 150, 0.14);
}
.plan .plan__fond--admin {
	fill: rgba(84, 108, 140, 0.14);
}
.plan .plan__fond--eau {
	fill: rgba(96, 150, 196, 0.16);
}
.plan .plan__fond--culte {
	fill: rgba(140, 116, 96, 0.14);
}
.plan .plan__zone {
	fill: rgba(122, 79, 163, 0.16);
	stroke: #7a4fa3;
	stroke-width: 1;
	pointer-events: auto;
	cursor: help;
}
.plan .plan__zone.survolee {
	fill: rgba(122, 79, 163, 0.32);
	stroke-width: 1.8;
}
.plan__rue--bord {
	stroke: rgba(20, 33, 61, 0.28);
	stroke-width: 2.6;
}
.plan__rue {
	stroke: #fdfcf9;
	stroke-width: 1.5;
}
.plan__route3--bord {
	stroke: rgba(20, 33, 61, 0.4);
	stroke-width: 2.6;
}
.plan__route3 {
	stroke: #fffdf6;
	stroke-width: 1.4;
}
.plan--rues .plan__route3--bord {
	stroke-width: 4;
}
.plan--rues .plan__route3 {
	stroke-width: 2.6;
}
.plan__route2--bord {
	stroke: #a8743a;
	stroke-width: 3.6;
}
.plan__route2 {
	stroke: #f8dca6;
	stroke-width: 2;
}
.plan__route1--bord {
	stroke: #9a4b22;
	stroke-width: 4.4;
}
.plan__route1 {
	stroke: #f0a35e;
	stroke-width: 2.6;
}
/* De loin, les grands axes restent discrets : ils situent, ils ne disputent pas l'aplat. */
.plan--loin .plan__route1--bord {
	stroke: rgba(20, 33, 61, 0.45);
	stroke-width: 2.2;
}
.plan--loin .plan__route1 {
	stroke: #f6e3cc;
	stroke-width: 1;
}
.plan--loin .plan__riviere {
	stroke-width: 1.2;
	opacity: 0.8;
}
.plan__fer {
	stroke: #4a5160;
	stroke-width: 1.6;
	stroke-dasharray: 6 3;
}
.plan--loin .plan__fer {
	stroke-width: 1;
	opacity: 0.55;
}
.plan__fer--lgv {
	stroke-width: 2;
}
.plan__tram {
	stroke: #a3266b;
	stroke-width: 1.6;
}
.plan__numero rect {
	fill: #fff6e8;
	stroke: #9a4b22;
	stroke-width: 0.8;
	vector-effect: non-scaling-stroke;
}
.plan__numero--A rect {
	fill: #9a4b22;
}
.plan__numero text {
	font-family: var(--font-sans);
	font-weight: 700;
	text-anchor: middle;
	fill: #6e3414;
	pointer-events: none;
}
.plan__numero--A text {
	fill: #fff;
}
/* Le liseré suit la taille du texte (attribut), jamais le zoom : un trait fin couleur papier, pas une pastille. */
.plan__nom {
	font-family: var(--font-sans);
	text-anchor: middle;
	pointer-events: none;
	paint-order: stroke;
	stroke: rgba(250, 248, 242, 0.92);
	stroke-linejoin: round;
}
.plan__nom--rue {
	fill: #5d6474;
	font-weight: 500;
	letter-spacing: 0.01em;
}
.plan__nom--eau {
	fill: #2f6f9e;
	font-style: italic;
	font-family: var(--font-serif);
}
/* Quartiers et hameaux : petites capitales espacées, comme sur un plan de ville ; zones du fond en italique gris. */
.plan__nom--lieu {
	fill: #6b5a48;
	font-weight: 600;
	font-variant: small-caps;
	letter-spacing: 0.08em;
}
.plan__nom--fond {
	fill: #6f7480;
	font-style: italic;
}
.plan__nom--zone {
	fill: #5b3780;
	font-weight: 600;
}
.salle__glyphe {
	flex: none;
	width: 10px;
	height: 10px;
	margin-top: 3px;
	border-radius: 2px;
	background: linear-gradient(135deg, var(--donnees-seq-2), var(--donnees-seq-4));
}
.salle__glyphe--symboles {
	border-radius: 50%;
	background: var(--donnees-seq-4);
	opacity: 0.75;
}
.salle__choix-mobile {
	display: none;
}
.salle__voile {
	fill: var(--surface);
	opacity: 0.8;
	pointer-events: none;
}
.salle__calque {
	pointer-events: none;
}
.salle__calque--occupation {
	opacity: 0.75;
}
/* L'estompage est une image grise, blanche hors des ombres : en multiplication, il creuse les versants sans masquer
   les couleurs dessous. */
.salle__calque--relief {
	mix-blend-mode: multiply;
}
.salle__legende-calque p {
	margin: 6px 0 4px;
}
.salle__legende-calque ul {
	margin: 0 0 4px;
	padding: 0;
	list-style: none;
}
.salle__legende-calque li {
	display: flex;
	align-items: center;
	gap: 6px;
	font-size: 12.5px;
}
.salle__legende-calque li i {
	width: 12px;
	height: 12px;
	border-radius: 2px;
}
.salle__legende-calque li small {
	margin-left: auto;
	color: var(--encre-3);
}
.salle__calques {
	margin: auto 0 0;
	padding: 10px 6px 0;
	border: 0;
	border-top: 1px solid var(--filet);
	font-size: 13px;
}
.salle__calques legend {
	padding: 0;
	margin-bottom: 4px;
	font-size: 11.5px;
	font-weight: 700;
	letter-spacing: 0.08em;
	text-transform: uppercase;
	color: var(--encre-3);
}
.salle__calques label {
	display: flex;
	align-items: center;
	gap: 7px;
	min-height: 30px;
	color: var(--encre-2);
	cursor: pointer;
}
.salle__calques input {
	accent-color: var(--terre);
}

/* La carte */
.salle__carte {
	min-width: 0;
	min-height: 0;
	border: 0;
	border-radius: 0;
}
.salle__carte svg {
	display: block;
	width: 100%;
	height: 100%;
	touch-action: none;
	cursor: default;
	user-select: none;
}
.salle__carte svg:focus-visible {
	outline: 3px solid var(--action);
	outline-offset: -3px;
}
.salle__svg--saisie {
	cursor: grabbing !important;
}
.salle__communes path {
	stroke: var(--surface);
	stroke-width: 0.7px;
	vector-effect: non-scaling-stroke;
	cursor: pointer;
	/* Pas de transition de couleur : sur 698 contours, chacune de ses images recalculait tous les styles (H2). */
	transition: opacity 0.35s ease;
}
/* De près, ce qui est hors de l'intercommunalité du territoire s'efface un peu ; de loin, toutes se lisent. */
.salle__communes path.hors {
	opacity: 0.6;
}
.salle__communes path.eteinte {
	opacity: 0.32;
}
.salle__communes path.semblable {
	opacity: 1;
	stroke: var(--encre);
	stroke-width: 1.6px;
	stroke-dasharray: 4 3;
}
.salle__communes--attente path {
	fill: var(--surface-sourde);
}
.salle__quartiers path {
	stroke: var(--surface);
	stroke-width: 0.8px;
}
.salle__limite-epci {
	fill: none;
	stroke: var(--encre);
	stroke-opacity: 0.4;
	stroke-width: 1px;
	pointer-events: none;
}
.salle__limite-epci.forte {
	stroke-opacity: 0.78;
	stroke-width: 1.5px;
}
.salle__limite-dep {
	fill: none;
	stroke: var(--encre);
	stroke-width: 1.8px;
	pointer-events: none;
}
.salle__propre {
	fill: none;
	stroke: var(--terre);
	stroke-width: 3px;
	stroke-linejoin: round;
	pointer-events: none;
}
.salle__parente {
	fill: none;
	stroke: var(--encre);
	stroke-width: 2.2px;
	stroke-linejoin: round;
	pointer-events: none;
}
.salle__survol {
	fill: none;
	stroke: var(--encre);
	stroke-width: 2px;
	pointer-events: none;
}
.salle__cercle {
	fill: var(--donnees-seq-4);
	fill-opacity: 0.68;
	stroke: var(--surface);
	stroke-width: 1px;
	cursor: pointer;
}
.salle__nom {
	font-family: var(--font-sans);
	font-weight: 600;
	fill: var(--encre);
	text-anchor: middle;
	paint-order: stroke;
	stroke: rgba(255, 255, 255, 0.9);
	stroke-width: 3px;
	stroke-linejoin: round;
	vector-effect: non-scaling-stroke;
	pointer-events: none;
}
.salle__nom.principale {
	font-weight: 700;
	letter-spacing: 0.01em;
}
.salle__nom--epci {
	font-weight: 700;
	letter-spacing: 0.07em;
	text-transform: uppercase;
	fill: var(--encre-2);
}

/* Lieux clés en volume */
.salle__lieu {
	cursor: pointer;
}
[class^='iso-'] {
	stroke: rgba(20, 33, 61, 0.5);
	stroke-width: 0.5px;
	stroke-linejoin: round;
	vector-effect: non-scaling-stroke;
}
.iso-g {
	fill: var(--mur);
}
.iso-d {
	fill: var(--mur-ombre);
}
.iso-h {
	fill: var(--mur-haut);
}
.iso-t {
	fill: var(--toit);
}
.iso-t2 {
	fill: var(--toit-ombre);
}
.iso-o {
	fill: var(--encre);
	fill-opacity: 0.72;
}
.salle__ombre {
	fill: rgba(20, 33, 61, 0.16);
	stroke: none;
}
.salle__lieu.survole {
	filter: drop-shadow(0 0 1.5px var(--surface)) drop-shadow(0 0 1px var(--encre));
}
.salle__lieu.choisi {
	filter: drop-shadow(0 0 2px var(--surface)) drop-shadow(0 0 2px var(--terre));
}
/* « +12 » : les lieux de la case qui n'ont pas trouvé place, comptés et non dessinés. */
.salle__plus {
	cursor: zoom-in;
}
.salle__plus rect {
	fill: var(--surface);
	stroke: var(--encre-3);
	stroke-width: 0.8px;
	vector-effect: non-scaling-stroke;
}
.salle__plus text {
	fill: var(--encre-2);
	font-size: 6.4px;
	font-weight: 600;
	font-variant-numeric: tabular-nums;
	text-anchor: middle;
	pointer-events: none;
}
.salle__plus:hover rect,
.salle__plus.survole rect {
	fill: var(--encre);
	stroke: var(--encre);
}
.salle__plus:hover text,
.salle__plus.survole text {
	fill: var(--surface);
}
.salle__fiche-familles {
	margin: 6px 0 0;
	padding: 0;
	list-style: none;
	font-size: 12.5px;
}
.salle__fiche-familles .num {
	margin-left: auto;
	padding-left: 12px;
	color: var(--encre-2);
}

/* Éléments flottants de la carte */
.salle__outils {
	position: absolute;
	top: 12px;
	right: 12px;
}
.salle__bouton-lieux svg {
	display: block;
	width: 20px;
	height: 20px;
	margin: auto;
	fill: none;
	stroke: currentColor;
	stroke-width: 1.6;
	stroke-linecap: round;
	stroke-linejoin: round;
}
/* Lieux cachés : le bouton s'efface et l'édifice est barré. */
.salle__bouton-lieux[aria-pressed='false'] {
	color: var(--encre-3);
	background: linear-gradient(to top right, transparent calc(50% - 0.8px), var(--encre-3) calc(50% - 0.8px), var(--encre-3) calc(50% + 0.8px), transparent calc(50% + 0.8px)) center / 24px 24px no-repeat, var(--surface);
}
.salle__bouton-lieux[aria-pressed='true'] {
	color: var(--terre, var(--encre));
}
.salle__echelle {
	position: absolute;
	right: 14px;
	bottom: 12px;
	display: flex;
	flex-direction: column;
	align-items: flex-end;
	gap: 2px;
	font-size: 11px;
	color: var(--encre-2);
	pointer-events: none;
}
.salle__echelle i {
	display: block;
	height: 5px;
	border: 1.5px solid var(--encre-2);
	border-top: 0;
}
/* Fil du rattachement et niveau de la carte, en haut à gauche */
.salle__repere-haut {
	position: absolute;
	top: 12px;
	left: 12px;
	display: flex;
	flex-direction: column;
	align-items: flex-start;
	gap: 6px;
	max-width: calc(100% - 90px);
	pointer-events: none;
}
.salle__repere-haut > * {
	pointer-events: auto;
}
.salle__fil ol {
	display: flex;
	flex-wrap: wrap;
	margin: 0;
	padding: 6px 12px;
	list-style: none;
	font-size: 13px;
}
.salle__fil li + li::before {
	content: '›';
	margin: 0 7px;
	color: var(--encre-3);
}
.salle__fil a {
	color: var(--encre-2);
}
.salle__niveaux {
	display: flex;
	gap: 2px;
	padding: 3px;
}
.salle__niveaux button {
	padding: 5px 11px;
	border: 0;
	border-radius: calc(var(--rayon-l) - 3px);
	background: none;
	color: var(--encre-2);
	font: 600 12.5px var(--font-sans);
	cursor: pointer;
}
.salle__niveaux button[aria-pressed='true'] {
	background: var(--encre);
	color: var(--surface);
}
/* Fiche de survol : sur le côté, jamais sous le pointeur */
.salle__fiche-survol {
	position: absolute;
	top: 12px;
	right: 64px;
	display: flex;
	flex-direction: column;
	gap: 2px;
	width: 260px;
	padding: 10px 14px 11px;
	font-size: 13px;
	line-height: 1.35;
	pointer-events: none;
}
.salle__fiche-survol.a-gauche {
	right: auto;
	left: 12px;
}
.salle__fiche-rang {
	margin: 0;
	font-size: 11px;
	font-weight: 700;
	letter-spacing: 0.06em;
	text-transform: uppercase;
	color: var(--encre-3);
}
.salle__fiche-nom {
	font-size: 16px;
	line-height: 1.25;
}
.salle__fiche-couche {
	margin-top: 6px;
	font-size: 12.5px;
	color: var(--encre-2);
}
.salle__fiche-valeur {
	font-size: 18px;
}
.salle__fiche-valeur .salle__origine {
	display: block;
	margin-top: 2px;
	font-size: 13px;
}
.salle__fiche-survol small {
	font-weight: 400;
	color: var(--encre-3);
}
.salle__fiche-action {
	margin-top: 6px;
	font-size: 12px;
}
.salle__legende {
	position: absolute;
	left: 12px;
	bottom: 12px;
	max-width: 270px;
	max-height: 58%;
	padding: 10px 12px;
	overflow: auto;
	font-size: 12.5px;
	line-height: 1.35;
}
.salle__legende p {
	margin: 0 0 4px;
}
.salle__legende-titre {
	display: flex;
	align-items: flex-start;
	gap: 8px;
	width: 100%;
	margin: 0 0 4px;
	padding: 0;
	border: 0;
	background: none;
	color: var(--encre);
	font: 700 12.5px/1.35 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.salle__legende-titre small {
	font-weight: 400;
	color: var(--encre-3);
}
.salle__legende-titre i {
	flex: none;
	width: 7px;
	height: 7px;
	margin: 4px 2px 0 auto;
	border-right: 1.5px solid var(--encre-2);
	border-bottom: 1.5px solid var(--encre-2);
	transform: rotate(45deg);
	transition: transform 0.2s;
}
.salle__legende.repliee .salle__legende-titre i {
	margin-top: 6px;
	transform: rotate(-135deg);
}
.salle__legende.repliee {
	max-width: 230px;
}
.salle__legende-quartiers p {
	font-weight: 700;
	color: var(--encre);
}
.salle__legende-quartiers select {
	max-width: 100%;
	font: inherit;
	font-weight: 400;
}
.salle__legende ul {
	display: flex;
	flex-direction: column;
	gap: 2px;
	margin: 0 0 4px;
	padding: 0;
	list-style: none;
}
.salle__legende li {
	display: flex;
	align-items: center;
	gap: 7px;
	color: var(--encre-2);
}
.salle__legende li i {
	flex: none;
	width: 16px;
	height: 11px;
	border-radius: 2px;
	box-shadow: inset 0 0 0 1px rgba(20, 33, 61, 0.12);
}
.salle__legende li small {
	margin-left: auto;
	padding-left: 8px;
	color: var(--encre-3);
	font-variant-numeric: tabular-nums;
}
.salle__legende-lieux {
	padding-top: 6px;
	border-top: 1px solid var(--filet);
	color: var(--encre-2);
}
.salle__legende-lieux p {
	margin: 0 0 4px;
}
.salle__legende-sur b {
	color: var(--encre);
}
.salle__legende-codes,
.salle__legende-codes span,
.salle__legende-codes i {
	width: 10px;
	height: 10px;
	border-radius: 2px;
	background: var(--toit);
}
.salle__sous-vues {
	display: flex;
	gap: 0;
	margin: 0 0 14px;
	border: 1px solid var(--filet);
	border-radius: 6px;
	overflow: hidden;
}
/* Porte d'entrée de la fenêtre « Acteurs » : cinq questions, chacune avec sa réponse en une ligne. */
.salle__porte {
	list-style: none;
	margin: 0 0 12px;
	padding: 0;
	display: grid;
	gap: 6px;
}
.salle__porte button {
	width: 100%;
	display: grid;
	grid-template-columns: 24px 1fr 14px;
	gap: 10px;
	align-items: start;
	text-align: left;
	padding: 10px 10px 10px 8px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	background: var(--surface);
	color: var(--encre);
	font: inherit;
	cursor: pointer;
}
.salle__porte button:hover,
.salle__porte button:focus-visible {
	border-color: var(--filet-fort);
	background: var(--surface-sourde);
}
.salle__porte .num {
	width: 22px;
	height: 22px;
	border-radius: 50%;
	border: 1px solid var(--encre-3);
	display: grid;
	place-items: center;
	font-size: 12px;
	color: var(--encre-2);
}
.salle__porte b {
	display: block;
	font-size: 14px;
	line-height: 1.3;
}
.salle__porte small {
	display: block;
	margin-top: 2px;
	font-size: 12.5px;
	line-height: 1.4;
	color: var(--encre-2);
}
.salle__porte i {
	font-style: normal;
	color: var(--encre-3);
	align-self: center;
}
.salle__ouvrir-acteurs {
	width: 100%;
	justify-content: center;
	margin-bottom: 14px;
}
.salle__cles-theme {
	margin: 0 0 14px;
}
.salle__blason {
	object-fit: contain;
}
.salle__cles-theme ul {
	list-style: none;
	margin: 0;
	padding: 0;
	display: grid;
	gap: 4px;
}
.salle__cles-theme button {
	width: 100%;
	display: grid;
	grid-template-columns: 30px minmax(0, 1fr);
	align-items: center;
	gap: 10px;
	padding: 5px 6px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	background: var(--surface);
	font: inherit;
	text-align: left;
	color: var(--encre);
	cursor: pointer;
}
.salle__cles-theme button:hover,
.salle__cles-theme button:focus-visible {
	border-color: var(--filet-fort);
}
.salle__cles-theme b {
	display: block;
	font-size: 12.5px;
	line-height: 1.25;
}
.salle__cles-theme small {
	display: block;
	font-size: 11.5px;
	color: var(--encre-3);
}
.salle__exercent {
	list-style: none;
	margin: 0;
	padding: 0;
}
.salle__exercent li {
	display: flex;
	justify-content: space-between;
	gap: 10px;
	padding: 5px 0;
	border-bottom: 1px solid var(--filet);
	font-size: 13px;
}
.salle__exercent small {
	color: var(--encre-3);
	white-space: nowrap;
}
.salle__perimetre {
	display: flex;
	align-items: baseline;
	justify-content: space-between;
	gap: 8px;
	margin: 0 0 12px;
	padding: 6px 10px;
	border-left: 3px solid var(--encre);
	background: var(--surface-sourde);
	font-size: 13px;
}
.salle__source {
	display: block;
	margin: 4px 0 0;
	font-size: 11.5px;
	line-height: 1.4;
	color: var(--encre-3);
}

/* Panneau */
.salle__panneau {
	display: flex;
	flex-direction: column;
	min-width: 0;
	min-height: 0;
	border-left: 1px solid var(--filet);
	background: var(--surface);
}
.salle__onglets {
	display: flex;
	flex: none;
	gap: 2px;
	padding: 0 8px;
	overflow-x: auto;
	scrollbar-width: none;
	border-bottom: 1px solid var(--filet);
}
.salle__onglets button {
	flex: none;
	min-height: 46px;
	padding: 0 10px;
	border: 0;
	background: none;
	color: var(--encre-2);
	font: 600 13.5px var(--font-sans);
	cursor: pointer;
}
.salle__onglets button[aria-selected='true'] {
	color: var(--encre);
	box-shadow: inset 0 -2px 0 var(--terre);
}
.salle__volet {
	flex: 1;
	min-height: 0;
	padding: 20px 26px 24px;
	overflow-y: auto;
	font-size: 15px;
	line-height: 1.5;
}
.salle__volet > p:first-child {
	margin-top: 0;
}
.salle__resume {
	margin: 0 0 6px;
	font-size: 17px;
	line-height: 1.5;
}
.salle__titre {
	margin: 18px 0 6px;
	font-size: 12px;
	font-weight: 700;
	letter-spacing: 0.06em;
	text-transform: uppercase;
	color: var(--encre-2);
}
.salle__repere {
	margin: 14px 0 0;
}
.salle .lien {
	padding: 0;
	border: 0;
	background: none;
	color: var(--action);
	font: inherit;
	text-align: left;
	text-decoration: underline;
	text-underline-offset: 3px;
	cursor: pointer;
}
.salle__question {
	margin: 4px 0 12px;
	font-family: var(--font-serif);
	font-size: 15.5px;
	line-height: 1.45;
}
.salle__lecture {
	margin: 0 0 10px;
	padding: 0;
	list-style: none;
}
.salle__lecture-titre {
	padding: 0;
	border: 0;
	background: none;
	color: var(--encre);
	font: 600 14px/1.3 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.salle__lecture-titre:hover {
	text-decoration: underline;
}
.salle__qmark {
	align-self: start;
	width: 22px;
	height: 22px;
	border: 1px solid var(--filet-fort);
	border-radius: 50%;
	background: var(--surface);
	color: var(--encre-2);
	font: 700 12px/1 var(--font-sans);
	cursor: help;
}
.salle__qmark[aria-expanded='true'] {
	background: var(--action);
	border-color: var(--action);
	color: #fff;
}
.salle__valeur {
	font-size: 18px;
	line-height: 1.3;
}
.salle__valeur .etat {
	font-size: 14px;
	font-weight: 600;
	color: var(--encre-2);
}
.salle__acteurs ul {
	margin: 0;
	padding: 0;
	list-style: none;
}
.salle__acteurs li {
	display: grid;
	grid-template-columns: 120px minmax(0, 1fr);
	gap: 10px;
	padding: 7px 0;
	border-bottom: 1px solid var(--filet);
}
.salle__fonction {
	font-size: 12.5px;
	line-height: 1.35;
	color: var(--encre-2);
}
.salle__personnes {
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.salle__personne {
	display: flex;
	align-items: center;
	gap: 9px;
}
.salle__initiales {
	flex: none;
	display: grid;
	place-items: center;
	width: 30px;
	height: 30px;
	border-radius: 50%;
	background: var(--action-fond);
	color: var(--action);
	font: 700 11.5px/1 var(--font-sans);
	letter-spacing: 0.03em;
}
/* Nuance : un anneau à la couleur de sa famille ; le libellé du ministère est écrit dessous. */
.salle__initiales.nuancee {
	background: var(--surface);
	color: var(--encre);
	box-shadow: inset 0 0 0 3px var(--nuance);
}
.salle__nuance {
	display: flex !important;
	align-items: center;
	gap: 5px;
}
.salle__majorite {
	display: flex;
	align-items: center;
	gap: 10px;
	margin: 0 0 6px;
	padding: 8px 10px;
	border-radius: var(--rayon-m, 6px);
	background: var(--surface-sourde);
	font-weight: 600;
}
.salle__familles {
	display: flex;
	flex-wrap: wrap;
	gap: 4px 14px;
	font-size: 12.5px;
	color: var(--encre-2);
}
.salle__identite {
	display: grid;
	gap: 6px;
	margin: 0 0 6px;
}
.salle__identite div {
	display: grid;
	grid-template-columns: 7.5em 1fr;
	gap: 8px;
	align-items: baseline;
}
.salle__vers-carte {
	display: inline-flex;
	gap: 7px;
	align-items: baseline;
	padding: 2px 4px;
	margin: -2px -4px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: inherit;
	text-align: left;
	cursor: pointer;
}
.salle__vers-carte:hover:not(:disabled) {
	background: var(--surface-sourde);
}
.salle__vers-carte:disabled {
	cursor: default;
}
.salle__sommaire {
	display: flex;
	flex-wrap: wrap;
	gap: 4px 6px;
	margin: 12px 0 4px;
}
.salle__sommaire a {
	display: inline-flex;
	align-items: center;
	min-height: 26px;
	padding: 0 9px;
	border: 1px solid var(--filet-fort);
	border-radius: var(--rayon-pilule);
	color: var(--encre-2);
	font-size: 12.5px;
	text-decoration: none;
}
.salle__sommaire a:hover {
	border-color: var(--encre);
	color: var(--encre);
}
.salle__section {
	border-bottom: 1px solid var(--filet);
	scroll-margin-top: 12px;
}
.salle__faits {
	list-style: none;
	margin: 0 0 10px;
	padding: 0;
	display: grid;
	gap: 9px;
	font-size: 14px;
	line-height: 1.45;
}
.salle__faits p {
	margin: 0;
}
.salle__faits .salle__source {
	display: block;
	margin-top: 1px;
}
.salle__noms {
	list-style: none;
	margin: 5px 0 2px;
	padding: 0 0 0 10px;
	border-left: 2px solid var(--filet);
	display: grid;
	gap: 4px;
	font-size: 13px;
}
.salle__liens {
	display: flex;
	flex-wrap: wrap;
	gap: 4px 12px;
	font-size: 13px;
}
.salle__chiffres {
	display: flex;
	flex-wrap: wrap;
	gap: 6px 18px;
	margin: 0 0 6px;
	color: var(--encre-2);
}
.salle__photo {
	margin: 10px 0 0;
}
.salle__photo img {
	display: block;
	width: 100%;
	height: auto;
	aspect-ratio: 3 / 2;
	object-fit: cover;
	border-radius: var(--rayon-m) var(--rayon-m) 0 0;
	background: var(--surface-sourde);
}
.salle__photo figcaption {
	padding: 4px 0 0;
	font-size: 11.5px;
	color: var(--encre-3);
}
.salle__photo + .salle__fiche-lieu {
	margin-top: 6px;
}
.salle__fiche-lieu {
	display: flex;
	gap: 12px;
	margin: 10px 0 12px;
	padding: 10px 12px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	background: var(--papier);
}
.salle__fiche-lieu h3 {
	margin: 0 0 2px;
	font: 600 16px/1.3 var(--font-serif);
}
.salle__fiche-lieu p {
	margin: 0 0 4px;
}
.salle__fiche-lieu svg,
.salle__lieux-liste svg {
	flex: none;
	overflow: visible;
}
.salle__lieux-liste {
	margin: 8px 0;
	padding: 0;
	list-style: none;
}
.salle__lieux-liste button {
	display: flex;
	align-items: center;
	gap: 8px;
	width: 100%;
	padding: 4px 6px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: inherit;
	text-align: left;
	cursor: pointer;
}
.salle__lieux-liste button:hover {
	background: var(--action-fond);
}
.salle__lieux-liste small {
	display: block;
	font-size: 12px;
	color: var(--encre-3);
}
.salle__zones {
	margin: 4px 0 8px;
	padding: 0;
	list-style: none;
}
.salle__zones button {
	display: flex;
	align-items: center;
	gap: 8px;
	width: 100%;
	padding: 4px 6px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: inherit;
	font-size: 14px;
	text-align: left;
	cursor: pointer;
}
.salle__zones button:hover {
	background: var(--action-fond);
}
.salle__zones small {
	display: block;
	font-size: 12px;
	color: var(--encre-3);
}
.salle__zones .salle__puce--zone {
	flex: none;
	margin: 0 9px 0 9px;
}
.salle__tranche {
	display: flex;
	align-items: baseline;
	gap: 8px;
	margin: 10px 0 0;
	padding-bottom: 2px;
	border-bottom: 1px solid var(--filet);
	color: var(--encre-2);
	font: 600 12px/1.3 var(--font-sans);
	letter-spacing: 0.02em;
	text-transform: uppercase;
}
.salle__tranche small {
	margin-left: auto;
	color: var(--encre-3);
	font-weight: 500;
}
.salle__legende-attente {
	display: block;
	margin-top: 2px;
	color: var(--encre-3);
	font-size: 12px;
}
.fenetre__role {
	margin: 0 0 6px;
	padding: 6px 8px;
	border-left: 3px solid var(--terre);
	background: var(--surface-sourde);
	font-size: 14px;
}

/* L'essentiel : une question, ses constats lus en phrases, l'évolution, puis ce que la carte montre. */
.essentiel__tete {
	margin-bottom: 10px;
}
.essentiel__question {
	margin: 2px 0 0;
	font: 600 19px/1.3 var(--font-serif);
	color: var(--encre);
}
.essentiel__constats {
	margin: 0;
	padding: 0;
	list-style: none;
	counter-reset: constat;
}
.essentiel__constats > li {
	padding: 10px 0 12px;
	border-top: 1px solid var(--filet);
}
.essentiel__constats > li.active {
	box-shadow: inset 3px 0 0 var(--terre);
	padding-left: 10px;
}
.essentiel__ligne {
	display: flex;
	align-items: center;
	gap: 6px;
}
.essentiel__couche {
	display: inline-flex;
	align-items: center;
	gap: 6px;
	padding: 0;
	border: 0;
	background: none;
	color: var(--encre-2);
	font: 600 13px/1.3 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.essentiel__couche:hover {
	color: var(--action);
	text-decoration: underline;
}
.essentiel__couche i {
	flex: none;
	width: 10px;
	height: 10px;
	border-radius: 2px;
}
.essentiel__valeur {
	margin: 4px 0 2px;
	color: var(--encre);
	font: 700 22px/1.2 var(--font-sans);
}
.essentiel__valeur.longue {
	font: 600 16px/1.35 var(--font-sans);
}
.essentiel__valeur.etat {
	color: var(--encre-3);
	font: 500 14px/1.3 var(--font-sans);
}
.essentiel__lecture {
	margin: 0 0 6px;
	color: var(--encre);
	font-size: 15px;
	line-height: 1.45;
}
.essentiel__reperes {
	display: flex;
	flex-wrap: wrap;
	gap: 4px 14px;
	margin: 0 0 4px;
	color: var(--encre-2);
	font-size: 13px;
}
.essentiel__reperes b {
	color: var(--encre);
	font-weight: 600;
}
.essentiel__position {
	flex-basis: 100%;
	color: var(--encre-2);
	font-style: italic;
}
.essentiel__bloc {
	margin-top: 14px;
	padding-top: 10px;
	border-top: 1px solid var(--filet);
}
.essentiel__bloc h4 {
	margin: 0 0 6px;
	color: var(--encre-2);
	font: 600 12px/1.3 var(--font-sans);
	letter-spacing: 0.04em;
	text-transform: uppercase;
}
.essentiel__evolutions,
.essentiel__roles {
	margin: 0;
	padding: 0;
	list-style: none;
}
.essentiel__evolutions li {
	display: grid;
	grid-template-columns: 1fr auto;
	column-gap: 10px;
	row-gap: 1px;
	padding: 6px 0;
}
.essentiel__evolutions li > :not(svg) {
	grid-column: 1;
}
.essentiel__etincelle {
	grid-column: 2;
	grid-row: 1 / span 3;
	align-self: center;
	overflow: visible;
}
.essentiel__etincelle polyline {
	fill: none;
	stroke: var(--donnees-seq-4);
	stroke-width: 2;
	stroke-linejoin: round;
	stroke-linecap: round;
}
.essentiel__etincelle circle {
	fill: var(--donnees-seq-5);
	stroke: var(--surface);
	stroke-width: 1;
}
.essentiel__etincelle circle.debut {
	fill: var(--surface);
	stroke: var(--donnees-seq-4);
}
.essentiel__graphique .essentiel__lecture {
	margin: 0 0 4px;
}
.essentiel__graphique :global(.barres) {
	margin: 8px 0;
}
.essentiel__evolutions li + li {
	border-top: 1px dotted var(--filet);
}
.essentiel__evolutions span {
	color: var(--encre-2);
	font-size: 13px;
}
.essentiel__evolutions b {
	color: var(--encre);
	font-weight: 600;
	font-size: 15px;
}
.essentiel__roles li {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 10px;
	padding: 4px 0;
}
.essentiel__roles button {
	display: inline-flex;
	align-items: center;
	text-align: left;
}
.essentiel__roles b {
	color: var(--encre);
	font-weight: 600;
}
.essentiel__methode {
	margin-top: 16px;
}

/* ------------------------------------------------------------ acteurs : trois codes visuels
   Forme = nature du lieu ; couleur du toit = famille (qui en est responsable) ; socle = jusqu'où il agit.
   Murs clairs et froids, en béton et en verre, pour ne pas se confondre avec la pierre des monuments. */
.acteur {
	--mur: #f4f5f7;
	--mur-ombre: #cbd2dc;
	--mur-haut: #fcfcfd;
}
.fam-collectivite {
	--toit: #2f5d8c;
	--toit-ombre: #1f4066;
}
.fam-etat {
	--toit: #4f4a8c;
	--toit-ombre: #363265;
}
.fam-justice {
	--toit: #7a4e7e;
	--toit-ombre: #573759;
}
.fam-securite {
	--toit: #24344f;
	--toit-ombre: #162236;
}
.fam-social {
	--toit: #2a7a70;
	--toit-ombre: #1c5850;
}
.fam-emploi {
	--toit: #5b7f3a;
	--toit-ombre: #415c28;
}
.fam-professions {
	--toit: #8a6a2e;
	--toit-ombre: #644b1f;
}
.fam-employeur_prive {
	--toit: #c9962e;
	--toit-ombre: #98701f;
}
.fam-employeur_public {
	--toit: #7f9cbf;
	--toit-ombre: #5a7a9f;
}
.fam-employeur_ess {
	--toit: #b0567a;
	--toit-ombre: #853d5a;
}
.fam-transport {
	--toit: #4a5468;
	--toit-ombre: #30374a;
}
.salle__socle {
	--mur: #e6e1d6;
	--mur-ombre: #c2b9a6;
	--mur-haut: #f0ece4;
}
.salle__socle-vide {
	fill: none;
	stroke: var(--encre-3);
	stroke-width: 1px;
	stroke-dasharray: 2 1.5;
}
.salle__attache {
	stroke: var(--encre-3);
	stroke-width: 1px;
	stroke-dasharray: 2 2;
	pointer-events: none;
}
.salle__ancre {
	fill: rgba(181, 83, 46, 0.12);
	stroke: var(--terre);
	stroke-width: 2px;
	pointer-events: none;
}
.salle__puce {
	display: inline-block;
	flex: none;
	width: 11px;
	height: 11px;
	margin-right: 6px;
	border-radius: 2px;
	background: var(--toit);
	vertical-align: -1px;
	box-shadow: inset 0 -3px 0 var(--toit-ombre);
}
.salle__mini {
	flex: none;
	overflow: visible;
}

/* Colonne de gauche : les familles du thème, à montrer ou cacher */
.salle__familles-theme {
	display: flex;
	flex-direction: column;
	gap: 1px;
	margin-top: 10px;
	padding-top: 10px;
	border-top: 1px solid var(--filet);
}
.salle__famille {
	display: flex;
	align-items: center;
	width: 100%;
	min-height: 30px;
	padding: 4px 8px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: 500 13px/1.25 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.salle__famille:hover {
	background: var(--surface-sourde);
}
.salle__famille span {
	flex: 1;
	min-width: 0;
}
.salle__famille small {
	padding-left: 6px;
	color: var(--encre-3);
	font-size: 12px;
}
.salle__famille[aria-pressed='false'] {
	color: var(--encre-3);
}
.salle__famille[aria-pressed='false'] span {
	text-decoration: line-through;
	text-decoration-color: var(--encre-3);
}
.salle__famille[aria-pressed='false'] .salle__puce {
	background: transparent;
	box-shadow: inset 0 0 0 1.5px var(--toit);
}
.salle__vers-lieux {
	margin: 6px 8px 0;
	padding: 0;
	border: 0;
	background: none;
	color: var(--action);
	font: 600 13px/1.3 var(--font-sans);
	text-align: left;
	text-decoration: underline;
	text-underline-offset: 3px;
	cursor: pointer;
}

/* Panneau : les lieux du thème */
.salle__lieux-tete {
	margin: 0 0 6px;
}
.salle__lieux-tete .surtitre {
	margin: 0;
}
.salle__lieux-compte {
	margin: 0 0 14px;
	color: var(--encre-2);
}
.salle__lieux-compte .legende {
	display: block;
	margin-top: 2px;
}
.salle__groupe {
	margin: 0 0 14px;
	padding: 12px 0 0;
	border-top: 1px solid var(--filet);
}
.salle__groupe-titre {
	display: flex;
	align-items: center;
	margin: 0 0 2px;
	font: 700 14.5px/1.3 var(--font-sans);
	color: var(--encre);
}
.salle__groupe-titre span {
	flex: 1;
}
.salle__groupe-titre small {
	color: var(--encre-3);
	font-weight: 600;
}
.salle__groupe-titre--petit {
	margin-top: 12px;
	font-size: 13.5px;
}
.salle__groupe .legende {
	margin: 0 0 4px;
}
.salle__ailleurs {
	margin: 18px 0 8px;
	padding: 4px 14px 8px;
	border-radius: var(--rayon-m);
	background: var(--papier);
	border: 1px solid var(--filet);
}
.salle__pourquoi {
	margin: 18px 0 10px;
	padding: 10px 14px;
	border-radius: var(--rayon-m);
	background: var(--surface-sourde);
	font-size: 13.5px;
}
.salle__pourquoi summary {
	font-weight: 700;
	cursor: pointer;
}
.salle__pourquoi p {
	margin: 8px 0 0;
}

/* Fenêtre d'un lieu */
.salle__retour {
	margin: 0 0 12px;
	padding: 4px 10px 4px 6px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-pilule);
	background: var(--surface);
	color: var(--action);
	font: 600 13px/1.3 var(--font-sans);
	cursor: pointer;
}
.salle__retour:hover {
	background: var(--action-fond);
}
.fenetre__tete {
	display: flex;
	gap: 14px;
	align-items: center;
	margin: 0 -26px 0;
	padding: 14px 26px 16px;
	/* Bandeau teinté de la couleur de la famille : on sait d'un coup d'œil qui est derrière le lieu. */
	background: linear-gradient(135deg, color-mix(in srgb, var(--toit) 13%, var(--surface)), color-mix(in srgb, var(--toit) 4%, var(--surface)));
	border-top: 3px solid var(--toit);
	border-bottom: 1px solid var(--filet);
}
.fenetre__maquette {
	flex: none;
	display: grid;
	place-items: center;
	width: 112px;
	height: 112px;
	border-radius: 50%;
	background: radial-gradient(circle at 50% 62%, var(--surface) 0 56%, transparent 57%);
}
.fenetre__titres {
	min-width: 0;
}
.fenetre__famille {
	margin: 0 0 3px;
	font-size: 11.5px;
	font-weight: 700;
	letter-spacing: 0.06em;
	text-transform: uppercase;
	color: var(--toit-ombre);
}
.fenetre__tete h3 {
	margin: 0 0 4px;
	font: 600 19px/1.25 var(--font-serif);
	color: var(--encre);
	overflow-wrap: anywhere;
}
.fenetre__enseigne {
	margin: 0 0 2px;
	font-size: 13px;
	color: var(--encre-2);
}
.fenetre__ou {
	margin: 0;
	font-size: 13.5px;
}
.fenetre__bloc {
	padding: 14px 0 4px;
	border-bottom: 1px solid var(--filet);
}
.fenetre__bloc:last-child {
	border-bottom: 0;
}
.fenetre__bloc h4 {
	margin: 0 0 6px;
	font-size: 12px;
	font-weight: 700;
	letter-spacing: 0.06em;
	text-transform: uppercase;
	color: var(--encre-2);
}
.fenetre__bloc p {
	margin: 0 0 8px;
}
.fenetre__pourquoi > p:first-of-type {
	font-family: var(--font-serif);
	font-size: 15.5px;
	line-height: 1.5;
}
.fenetre__themes {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 6px;
	font-size: 13px;
	color: var(--encre-3);
}
.fenetre__themes button {
	padding: 2px 10px;
	border: 1px solid var(--filet-fort);
	border-radius: var(--rayon-pilule);
	background: var(--surface);
	color: var(--encre);
	font: 600 12.5px/1.4 var(--font-sans);
	cursor: pointer;
}
.fenetre__themes button:hover {
	border-color: var(--action);
	color: var(--action);
}
.fenetre__ressort {
	display: flex;
	align-items: flex-start;
	gap: 10px;
}
.fenetre__ressort svg {
	flex: none;
	margin-top: 2px;
	overflow: visible;
}
.fenetre__action {
	margin: 0 0 8px;
	padding: 6px 12px;
	border: 1px solid var(--action);
	border-radius: var(--rayon-m);
	background: var(--surface);
	color: var(--action);
	font: 600 13px/1.3 var(--font-sans);
	cursor: pointer;
}
.fenetre__action[aria-pressed='true'],
.fenetre__action:hover {
	background: var(--action);
	color: var(--surface);
}
.fenetre__communes {
	margin: 0 0 8px;
	font-size: 13px;
	color: var(--encre-2);
}
.fenetre__communes summary {
	cursor: pointer;
	color: var(--action);
}
.fenetre__dl {
	margin: 0 0 8px;
}
.fenetre__dl > div {
	display: grid;
	grid-template-columns: 112px minmax(0, 1fr);
	gap: 10px;
	padding: 5px 0;
	border-top: 1px dotted var(--filet);
}
.fenetre__dl > div:first-child {
	border-top: 0;
}
.fenetre__dl dt {
	font-size: 12.5px;
	font-weight: 600;
	color: var(--encre-3);
}
.fenetre__dl dd {
	margin: 0;
	overflow-wrap: anywhere;
}
.fenetre__dl ul {
	margin: 0;
	padding: 0;
	list-style: none;
}
.fenetre__dl small {
	color: var(--encre-3);
}
.fenetre__lien {
	font-weight: 600;
}
.fenetre__liste {
	margin: 0 0 8px;
	padding-left: 18px;
	font-size: 14px;
}
.fenetre__marches {
	margin: 0 0 8px;
	padding: 0;
	list-style: none;
}
.fenetre__marches li {
	padding: 6px 0;
	border-top: 1px dotted var(--filet);
}
.fenetre__marches b {
	display: block;
	font-weight: 600;
	font-size: 14px;
}
.fenetre__marches small {
	color: var(--encre-3);
}
.fenetre__echelles {
	width: 100%;
	margin: 0 0 6px;
	border-collapse: collapse;
	font-size: 13.5px;
}
.fenetre__echelles th,
.fenetre__echelles td {
	padding: 6px 4px;
	border-bottom: 1px solid var(--filet);
	text-align: right;
	vertical-align: top;
}
.fenetre__echelles thead th {
	font-size: 11.5px;
	font-weight: 700;
	color: var(--encre-3);
}
.fenetre__echelles tbody th {
	font-weight: 400;
	text-align: left;
}
.fenetre__echelles tbody th small {
	display: block;
	color: var(--encre-3);
	font-size: 11.5px;
}
.fenetre__echelles td:nth-child(2) {
	font-weight: 700;
}
.fenetre__echelles .lien[aria-pressed='true'] {
	font-weight: 700;
	text-decoration-thickness: 2px;
}
.fenetre__voisins {
	margin: 0 0 8px;
	padding: 0;
	list-style: none;
}
.fenetre__voisins button {
	display: flex;
	align-items: center;
	gap: 8px;
	width: 100%;
	padding: 4px 6px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: inherit;
	text-align: left;
	cursor: pointer;
}
.fenetre__voisins button:hover {
	background: var(--action-fond);
}
.fenetre__voisins small {
	display: block;
	font-size: 12px;
	color: var(--encre-3);
}
.salle__fiche-rang .salle__puce {
	width: 9px;
	height: 9px;
}

/* Écran moyen : les modes passent en bandeau au-dessus, la carte et le panneau restent côte à côte. */
/* Sur la page « Carte », la salle remplit l'écran laissé par l'en-tête : aucun défilement dessous. */
:global(.terr--carte) .salle {
	width: 100%;
	height: 100%;
	margin: 0;
}
/* ---------------------------------------------------------------- qui tient la compétence */
.salle__lectures {
	display: flex;
	margin: 0 0 10px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	overflow: hidden;
}
.salle__lectures button {
	flex: 1 1 0;
	padding: 6px 6px;
	border: 0;
	background: var(--surface);
	color: var(--encre-2);
	font: 600 12px/1.25 var(--font-sans);
	cursor: pointer;
}
.salle__lectures button + button {
	border-left: 1px solid var(--filet);
}
.salle__lectures button[aria-pressed='true'] {
	background: var(--encre);
	color: var(--surface);
}
.salle__court {
	display: none;
}
.salle__politiques {
	margin: 0;
	padding: 0;
	list-style: none;
}
.salle__politiques small {
	display: block;
	color: var(--encre-3);
	font-size: 11.5px;
	font-weight: 400;
}
.salle__du-theme {
	display: inline-block;
	width: 6px;
	height: 6px;
	margin: 0 0 2px 6px;
	border-radius: 50%;
	background: var(--terre);
	vertical-align: middle;
}
.salle__communes--competence path {
	fill-opacity: 0.66;
}
.salle__communes--competence path[fill^='var(--salle-plusieurs'] {
	fill-opacity: 0.88;
}
.salle__communes--competence path.hors {
	opacity: 0.9;
}
.salle__porteur-nom {
	font-family: var(--font-sans);
	font-weight: 700;
	letter-spacing: 0.02em;
	fill: var(--encre);
	text-anchor: middle;
	paint-order: stroke;
	stroke: rgba(255, 255, 255, 0.88);
	stroke-linejoin: round;
	pointer-events: none;
}
.salle__legende-porteurs li {
	display: block;
}
.salle__legende-porteurs li:not(:has(button)) {
	display: flex;
}
.salle__legende-porteurs button {
	display: flex;
	align-items: center;
	gap: 8px;
	width: 100%;
	padding: 2px 4px;
	margin: 0 -4px;
	border: 0;
	border-radius: 3px;
	background: none;
	color: inherit;
	font: inherit;
	text-align: left;
	cursor: pointer;
}
.salle__legende-porteurs button:hover {
	background: var(--surface-sourde);
}
.salle__legende-porteurs button[aria-pressed='true'] {
	background: var(--action-fond);
	font-weight: 600;
}
.salle__legende-porteurs button i {
	flex: none;
	width: 16px;
	height: 11px;
	border-radius: 2px;
	box-shadow: inset 0 0 0 1px rgba(20, 33, 61, 0.12);
}
.salle__legende-porteurs button small {
	margin-left: auto;
	white-space: nowrap;
}
.salle__legende-porteurs em {
	font-style: normal;
	color: var(--encre-3);
}
.salle__legende-reste {
	color: var(--encre-3);
	font-size: 12px;
}
.case-soi,
.competence__porteurs i.soi,
.salle__fiche-porteur i.soi {
	background: repeating-linear-gradient(45deg, var(--salle-porteur-soi) 0 2px, var(--salle-porteur-soi-fond) 2px 5px);
}
.salle__fiche-porteur {
	display: flex;
	align-items: baseline;
	gap: 7px;
	margin-top: 4px;
	font-size: 14.5px;
	line-height: 1.3;
}
.salle__fiche-porteur i {
	flex: none;
	width: 12px;
	height: 12px;
	border-radius: 2px;
	transform: translateY(1px);
}
.competence__resume {
	margin: 0 0 12px;
}
.competence__porteurs {
	margin: 0;
	padding: 0;
	list-style: none;
}
.competence__porteurs li {
	display: grid;
	grid-template-columns: 16px minmax(0, 1fr) auto auto;
	align-items: baseline;
	gap: 4px 10px;
	padding: 7px 0;
	border-bottom: 1px solid var(--filet);
	font-size: 13.5px;
}
.competence__porteurs li > i {
	width: 14px;
	height: 14px;
	border-radius: 3px;
	transform: translateY(2px);
}
.competence__porteurs span small {
	display: block;
	color: var(--encre-3);
	font-size: 12px;
}
.competence__porteurs .num {
	color: var(--encre-2);
	font-size: 12.5px;
	white-space: nowrap;
}
.competence__porteurs .lien {
	font-size: 12.5px;
}
.competence__transferts {
	margin: 4px 0 0;
	padding-left: 18px;
	font-size: 13px;
}
.competence__departement {
	margin: 0 0 6px;
	font-size: 14px;
	line-height: 1.5;
}
.competence__methode {
	margin-top: 14px;
}
.competence__methode summary {
	cursor: pointer;
	font-size: 13px;
	font-weight: 600;
	color: var(--encre-2);
}

/* Fiche ancrée : le territoire de la page, sur la carte, relié à lui par un trait */
.salle__fiche-ancree {
	position: absolute;
	right: 54px;
	z-index: 30;
	display: flex;
	flex-direction: column;
	width: min(340px, calc(100% - 24px));
	padding: 10px 0 4px;
	overflow: auto;
	font-size: 13px;
	line-height: 1.4;
}
.salle__fiche-ancree.basse {
	top: auto;
	right: 12px;
	bottom: 12px;
	left: 12px;
	width: auto;
	max-height: 52%;
}
.salle__legende.sous-fiche {
	display: none;
}
.salle__carte svg.salle__trait {
	position: absolute;
	inset: 0;
	z-index: 29;
	pointer-events: none;
}
.salle__trait path {
	fill: none;
	stroke: var(--encre);
	stroke-width: 1.5;
	stroke-dasharray: 4 3;
}
.salle__trait circle {
	fill: var(--surface);
	stroke: var(--encre);
	stroke-width: 1.6;
}
.fiche__tete {
	display: grid;
	grid-template-columns: 1fr auto;
	column-gap: 8px;
	padding: 0 12px 8px;
	border-bottom: 1px solid var(--filet);
}
.fiche__tete .surtitre {
	margin: 0;
	font-size: 11px;
	font-weight: 700;
	letter-spacing: 0.06em;
	text-transform: uppercase;
	color: var(--encre-3);
}
.fiche__tete b {
	grid-column: 1;
	font: 600 17px/1.25 var(--font-serif);
}
.fiche__fermer {
	grid-column: 2;
	grid-row: 1 / span 2;
	align-self: start;
	padding: 0 8px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre-2);
	font: 600 15px/1.4 var(--font-sans);
	cursor: pointer;
}
.fiche__fermer:hover {
	color: var(--encre);
	border-color: var(--filet-fort);
}
.fiche__rubrique + .fiche__rubrique {
	border-top: 1px solid var(--filet);
}
.fiche__rubrique h4 {
	margin: 0;
}
.fiche__rubrique h4 button {
	display: flex;
	align-items: center;
	justify-content: space-between;
	width: 100%;
	padding: 7px 12px;
	border: 0;
	background: none;
	color: var(--encre);
	font: 600 13.5px var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.fiche__rubrique h4 button:hover {
	background: var(--surface-sourde);
}
.fiche__rubrique h4 i::after {
	content: '+';
	font-style: normal;
	color: var(--encre-3);
}
.fiche__rubrique.ouverte h4 i::after {
	content: '−';
}
.fiche__rubrique > :not(h4) {
	margin: 0 12px 8px;
}
.fiche__rubrique ul {
	padding: 0;
	list-style: none;
}
.fiche__rubrique p {
	margin-top: 0;
}
.fiche__tient,
.fiche__moyens {
	margin-left: 6px !important;
	margin-right: 6px !important;
}
.fiche__tient button,
.fiche__moyens button {
	display: grid;
	grid-template-columns: 1fr auto;
	align-items: baseline;
	gap: 10px;
	width: 100%;
	padding: 3px 6px;
	border: 0;
	border-radius: var(--rayon-s);
	background: none;
	color: var(--encre);
	font: 13px/1.35 var(--font-sans);
	text-align: left;
	cursor: pointer;
}
.fiche__tient button:hover,
.fiche__moyens button:hover,
.fiche__tient button[aria-pressed='true'] {
	background: var(--surface-sourde);
}
.fiche__tient b {
	display: flex;
	align-items: center;
	justify-content: flex-end;
	gap: 5px;
	max-width: 190px;
	font-weight: 600;
	text-align: right;
}
.fiche__tient b i {
	flex: none;
	width: 10px;
	height: 10px;
	border: 1px solid rgba(0, 0, 0, 0.18);
	border-radius: 2px;
}
.fiche__tient b i:not([style]):not(.soi) {
	display: none;
}
.fiche__tient b i.soi {
	background: repeating-linear-gradient(135deg, var(--salle-porteur-soi) 0 1.5px, var(--salle-porteur-soi-fond) 1.5px 4px);
}
.fiche__moyens b {
	font-weight: 600;
	white-space: nowrap;
}
/* Budget propre de l'intercommunalité ou du département : des montants, sans bulle ni position. */
.fiche__budget li {
	display: grid;
	grid-template-columns: 1fr auto;
	align-items: baseline;
	gap: 10px;
	padding: 3px 6px;
	font: 13px/1.35 var(--font-sans);
}
.fiche__sous {
	margin: 6px 12px 2px !important;
	font: 600 11.5px/1.3 var(--font-sans);
	color: var(--encre-2);
}
.fiche__moyens small {
	font-weight: 400;
	color: var(--encre-2);
}
.fiche__signe {
	font-size: 10.5px;
	font-style: normal;
	color: var(--encre-2);
}
.fiche__etat {
	color: var(--encre-3);
}
.fiche__liste li {
	padding: 3px 0;
}
.fiche__liste li small {
	display: block;
	font-size: 12px;
	color: var(--encre-2);
}
.fiche__liste a {
	font-size: 12px;
}
.salle__fil-fiche {
	display: inline-flex;
	align-items: center;
	gap: 4px;
	padding: 0;
	border: 0;
	background: none;
	color: var(--encre);
	font: 600 13px var(--font-sans);
	text-decoration: underline dotted var(--encre-3);
	text-underline-offset: 3px;
	cursor: pointer;
}
.salle__fil-fiche i {
	font-size: 10px;
	font-style: normal;
	transition: transform 0.15s;
}
.salle__fil-fiche[aria-expanded='true'] i {
	transform: rotate(90deg);
}

@media (max-width: 1100px) {
	.salle {
		grid-template-columns: minmax(0, 1fr) clamp(340px, 40%, 440px);
		grid-template-rows: auto minmax(0, 1fr);
		height: clamp(580px, 84vh, 860px);
	}
	.salle__modes {
		grid-column: 1 / -1;
		flex-direction: row;
		flex-wrap: wrap;
		align-items: center;
		gap: 6px 10px;
		padding: 8px 10px;
		border-right: 0;
		border-bottom: 1px solid var(--filet);
		overflow: visible;
	}
	.salle__rubrique,
	.salle__couches,
	.salle__questions,
	.salle__toutes,
	.salle__familles-theme {
		display: none;
	}
	.salle__modes > ul {
		display: flex;
		gap: 4px;
		width: 100%;
		overflow-x: auto;
		scrollbar-width: none;
	}
	/* Le bandeau choisit le thème : la barre ne garde que la question, la couche et les calques. */
	.salle.avec-bandeau {
		grid-template-rows: auto auto minmax(0, 1fr);
	}
	.salle__bandeau {
		grid-auto-columns: minmax(128px, 1fr);
	}
	.jauge {
		padding: 6px 8px;
	}
	.salle__modes--bandeau > ul {
		display: none;
	}
	.salle__mode {
		white-space: nowrap;
		border: 1px solid var(--filet);
	}
	.salle__mode kbd {
		display: none;
	}
	.salle__choix-mobile {
		display: block;
		flex: 1 1 220px;
		max-width: 420px;
	}
	.salle__lectures {
		flex: none;
		margin: 0;
	}
	.salle__lectures button {
		min-height: 40px;
		padding: 0 12px;
		font-size: 13px;
	}
	.salle__long {
		display: none;
	}
	.salle__court {
		display: inline;
	}
	.salle__politiques {
		display: none;
	}
	.salle__choix-mobile select {
		width: 100%;
		min-height: 40px;
		font: inherit;
	}
	/* Les calques passent dans un menu : la barre reste sur deux lignes, la carte garde la hauteur. */
	.salle__bouton-calques {
		display: inline-flex;
		align-items: center;
		min-height: 40px;
		padding: 0 12px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--surface);
		color: var(--encre);
		font: 600 14px var(--font-sans);
		cursor: pointer;
	}
	.salle__bouton-calques[aria-expanded='true'] {
		background: var(--action-fond);
	}
	.salle__modes {
		position: relative;
	}
	.salle__calques {
		display: none;
		position: absolute;
		z-index: 20;
		top: 100%;
		right: 10px;
		flex-direction: column;
		gap: 6px;
		margin: 4px 0 0;
		padding: 10px 14px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--surface);
		box-shadow: 0 6px 20px rgba(20, 33, 61, 0.14);
	}
	.salle__calques.ouvert {
		display: flex;
	}
	.salle__calques legend {
		display: none;
	}
}
/* Téléphone : une colonne ; la carte, puis le panneau, qui suit la page au lieu de défiler à part. */
@media (max-width: 760px) {
	.salle__fiche-ancree.basse {
		position: fixed;
		right: 8px;
		bottom: 8px;
		left: 8px;
		z-index: 45;
		max-height: 70vh;
	}
	/* Sur la page « Carte », la carte puis le panneau, qui défile à part : la page, elle, ne défile pas. */
	:global(.terr--carte) .salle {
		grid-template-rows: auto minmax(0, 1fr) minmax(0, 42%);
		height: 100%;
	}
	/* La carte garde au moins 180 pixels : le panneau cède la place sur un écran bas. */
	:global(.terr--carte) .salle.avec-bandeau {
		grid-template-rows: auto auto minmax(180px, 1fr) minmax(0, 40%);
	}
	/* Au doigt, le bandeau défile ; chaque jauge garde le thème, la valeur et la bande, la bulle donne le reste. */
	.salle__bandeau {
		grid-auto-columns: minmax(138px, 42%);
		scrollbar-width: none;
	}
	.jauge__theme kbd {
		display: none;
	}
	/* Le nom de la mesure quitte l'écran mais reste lu par les lecteurs d'écran. */
	.jauge__libelle {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip: rect(0, 0, 0, 0);
		white-space: nowrap;
	}
	:global(.terr--carte) .salle .salle__carte {
		height: auto;
		min-height: 0;
	}
	:global(.terr--carte) .salle .salle__volet {
		overflow: auto;
	}
	.salle {
		grid-template-columns: minmax(0, 1fr);
		grid-template-rows: none;
		height: auto;
	}
	.salle__carte {
		height: 62vh;
		min-height: 340px;
	}
	.salle__panneau {
		border-left: 0;
		border-top: 1px solid var(--filet);
	}
	.salle__volet {
		overflow: visible;
	}
	.salle__legende {
		max-width: 62%;
		font-size: 11.5px;
	}
}
</style>
