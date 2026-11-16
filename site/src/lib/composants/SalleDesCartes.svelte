<script module>
	// Ce qui survit d'une page de territoire à l'autre : fond, couches, lieux déjà chargés, et le dernier cadre de la
	// caméra, pour glisser d'une commune à son intercommunalité au lieu de recharger une carte. Rien n'est écrit chez le
	// visiteur (RG31) : cette mémoire disparaît avec l'onglet.
	const memoire = { fond: null, couches: {}, lieux: null, photos: null, definitions: null, quartiers: {}, cadre: null, acteurs: {}, communActeurs: null };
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
	import { MAQUETTES, priorite } from '../iso.js';
	import { lienApercu, lienIndicateur, lienTerritoire, lienTheme } from '../liens.js';
	import { familleDe } from '../provenance.js';
	import { formaterNombre } from '../texte.js';
	import ChaineActeurs from './ChaineActeurs.svelte';
	import Provenance from './Provenance.svelte';

	let { t, d } = $props();
	const C = $derived(d.carte);
	const ETATS = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé',
		hors_couverture: 'Hors du champ',
		pas_encore_disponible: 'Pas encore disponible',
		sans_objet: 'Sans objet'
	};
	const LIEUX_LISTE = 30;

	// ---------------------------------------------------------------- état de lecture (dans l'adresse)
	let modeId = $state(untrack(() => d.carte.dimensions[0].id));
	let coucheSlug = $state(untrack(() => d.carte.dimensions[0].couches[0]?.slug ?? ''));
	let voirLieux = $state(true);
	let lieuxCarte = $state(true); // lieux dessinés : suivent la case après l'image qui suit le geste (H2)
	let voirLimites = $state(true);
	let voirQuartiers = $state(false);
	let onglet = $state('profil');
	let volet = $state('profil'); // contenu montré : suit l'onglet après l'image qui suit le geste (H2)
	// Onglet « Acteurs » : par politique publique (qui est compétent, décide, met en œuvre, finance, contrôle) ou par
	// élus. Les fichiers sont demandés à la première ouverture ; un acteur peut montrer son périmètre sur la carte.
	let sousVue = $state('politiques');
	let chaines = $state(memoire.acteurs[untrack(() => t.slug)] ?? null);
	let communActeurs = $state(memoire.communActeurs);
	let perimetre = $state(null); // { id, nom, codes }
	const mode = $derived(C.dimensions.find((x) => x.id === modeId) ?? C.dimensions[0]);
	const couche = $derived(mode.couches.find((x) => x.slug === coucheSlug) ?? mode.couches[0] ?? null);

	// ---------------------------------------------------------------- données chargées après l'affichage
	let fond = $state(memoire.fond);
	let couches = $state({ ...memoire.couches });
	let lieux = $state(memoire.lieux);
	let photos = $state(memoire.photos);
	let definitions = $state(memoire.definitions);
	let quartiers = $state(memoire.quartiers[untrack(() => t.slug)] ?? null);
	// H2 (INP) : un geste se peint d'abord (bouton enfoncé, liste ouverte) ; le travail lourd vient à l'image suivante.
	const apresImage = () => new Promise((r) => requestAnimationFrame(() => setTimeout(r, 0)));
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
	let lieuChoisi = $state(null);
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
		const l = el?.closest?.('[data-l]')?.dataset.l;
		if (l) {
			const lieu = lieuxParId.get(l);
			return lieu ? { type: 'lieu', lieu } : null;
		}
		const q = el?.dataset?.q;
		if (q) return { type: 'quartier', code: q };
		const code = el?.dataset?.c;
		const c = code ? parCode.get(code) : null;
		if (!c) return null;
		const e = nomEpci.get(c.e);
		if (niveau === 'epci' && e) return { type: 'epci', c, e, href: echelle === 'epci' && e.c === t.code ? null : lienTerritoire('epci', e.s) };
		return { type: 'commune', c, e, href: echelle === 'commune' && c.c === t.code ? null : lienTerritoire('commune', c.s) };
	}

	// ---------------------------------------------------------------- adresse : mode, couche, calques
	function adresse() {
		const p = new URLSearchParams();
		if (modeId !== C.dimensions[0].id) p.set('m', modeId);
		if (couche && couche.slug !== mode.couches[0]?.slug) p.set('c', couche.slug);
		if (!voirLieux) p.set('lieux', 'non');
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
		coucheSlug = C.dimensions.find((x) => x.id === id)?.couches[0]?.slug ?? '';
		ouverte = null;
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
		const c = (m ?? mode).couches.find((x) => x.slug === q.get('c'));
		coucheSlug = c?.slug ?? (m ?? mode).couches[0]?.slug ?? '';
		if (q.get('lieux') === 'non') voirLieux = lieuxCarte = false;
		if (conteneur.clientWidth < 560) legendeOuverte = false;
		// La molette zoome la carte : l'écoute ne peut pas être passive, la page défilerait aussi.
		svg.addEventListener('wheel', molette, { passive: false });
		if (!fond) demander('fond', resolve('/cartes/fond.json')).then((f) => (fond = memoire.fond = f));
		if (!lieux) demander('lieux', resolve('/cartes/lieux.json')).then((x) => (lieux = memoire.lieux = x));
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
		if (volet !== 'acteurs' || !d.politiques) return;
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
			voirSemblables = false;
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
			lieuxMontres = LIEUX_LISTE;
			voirSemblables = false;
			perimetre = null;
			chaines = memoire.acteurs[s] ?? null;
			if (onglet === 'enjeux' && !d.enjeuxCarte.length) onglet = volet = 'profil';
			if (onglet === 'acteurs' && !d.politiques && !d.acteurs.length) onglet = volet = 'profil';
		});
	});
	function clavier(ev) {
		const el = ev.target;
		if (['INPUT', 'SELECT', 'TEXTAREA'].includes(el?.tagName) || ev.ctrlKey || ev.metaKey || ev.altKey) return;
		const n = Number(ev.key);
		if (n >= 1 && n <= C.dimensions.length) changerMode(C.dimensions[n - 1].id);
		if (ev.key === 'Escape') {
			lieuChoisi = null;
			ouverte = null;
		}
		if (ev.key === 'l' || ev.key === 'L') basculerLieux();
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

	// ---------------------------------------------------------------- cercles (couches d'effectifs)
	const cercles = $derived.by(() => {
		if (!donnees || vueCouche?.mode !== 'symboles' || !fond) return [];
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
	const lieuxParId = $derived(new Map(tousLieux.map((l) => [l.id, l])));
	// Une place par case d'écran, au lieu de la plus haute priorité ; les autres restent des points : la densité se
	// voit, rien ne se chevauche. Recalculé à chaque mouvement de caméra (quelques centaines de lieux).
	const affiches = $derived.by(() => {
		if (!lieuxCarte || !tousLieux.length || !largeurPx) return { icones: [], points: [] };
		// Vu de loin (tout le département), des cases plus larges : quelques édifices repères, la densité en points.
		const cote = (zoomPalier < 1.6 ? 64 : zoomPalier < 3 ? 48 : zoomPalier > 6 ? 30 : 38) / pxPalier;
		const visibles = tousLieux.filter((l) => l.x > champ[0] && l.x < champ[2] && l.y > champ[1] && l.y < champ[3]);
		const tri = [...visibles].sort((a, b) => b.rang - a.rang || a.id.localeCompare(b.id));
		const prises = new Set();
		const icones = [];
		const points = [];
		for (const l of tri) {
			const cle = `${Math.floor(l.x / cote)}:${Math.floor(l.y / cote)}`;
			if (prises.has(cle) && l !== lieuChoisi) points.push(l);
			else {
				prises.add(cle);
				icones.push(l);
			}
		}
		// Dessinés du fond vers l'avant : un édifice plus bas à l'écran passe devant.
		icones.sort((a, b) => a.y - b.y);
		return { icones, points };
	});
	const echelleIcone = $derived(Math.min(2.1, Math.max(1, 0.95 + 0.17 * Math.log2(Math.max(1, zoomPalier)))) / pxPalier);
	const toit = (p) => (p === 2 || p === 1 ? 'classe' : p === 0 ? 'inscrit' : p === -2 ? 'musee' : 'autre');
	const lienNotice = (l) => `https://pop.culture.gouv.fr/notice/${l.id.startsWith('PA') ? 'merimee' : 'museo'}/${l.id}`;
	const libelleLieu = (l) => [lieux?.types?.[l.type], lieux?.protections?.[String(l.p)], l.s].filter(Boolean).join(' · ');
	// Lieux du territoire, par commune puis par nom (aucun classement).
	const lieuxIci = $derived(
		tousLieux
			.filter((l) => (echelle === 'commune' ? l.c === t.code : echelle === 'epci' ? parCode.get(l.c)?.e === t.code : true))
			.sort((a, b) => (parCode.get(a.c)?.n ?? '').localeCompare(parCode.get(b.c)?.n ?? '', 'fr') || a.n.localeCompare(b.n, 'fr'))
	);
	let lieuxMontres = $state(LIEUX_LISTE);
	// Ce que montre le panneau se voit sur la carte : les semblables entrent dans le cadre, les quartiers aussi.
	const cadreDe = (codes) => {
		const b = unir([C.cadre, ...codes.map((c) => parCode.get(c)).filter(Boolean).map((c) => boite(c.d))]);
		return cadrer(b, rapport, C, 0.08);
	};
	function ouvrirOnglet(id) {
		onglet = id;
	}
	// Communes semblables du département : soulignées sur la carte, à la demande, et cadrées.
	let voirSemblables = $state(false);
	function basculerSemblables() {
		voirSemblables = !voirSemblables;
		if (voirSemblables) perimetre = null;
		if (voirSemblables && fond && d.semblables) voler(cadreDe([t.code, ...d.semblables.communes.map((c) => c.code)]));
	}
	// Un repère du profil ou d'un enjeu se montre sur la carte : son mode de lecture et sa couche.
	function montrerCouche(slug) {
		const m = C.dimensions.find((x) => x.couches.some((c) => c.slug === slug));
		if (!m) return;
		modeId = m.id;
		coucheSlug = slug;
		ouverte = null;
		ecrireAdresse();
	}
	const lienRepere = (id) => (d.themeDe[id] ? `${lienTheme(t.type, t.slug, d.themeDe[id])}#${id}` : null);
	let tousEcarts = $state(false);
	function basculerQuartiers(oui) {
		voirQuartiers = oui;
		if (oui) voler(cadreDe([]));
	}
	function choisirLieu(l, centrer = true) {
		lieuChoisi = l;
		if (!photos) demander('photos', resolve('/cartes/photos-lieux.json')).then((x) => (photos = memoire.photos = x));
		onglet = 'lieux';
		if (centrer) {
			const l2 = Math.min(vue.l, 260);
			voler({ x: l.x - l2 / 2, y: l.y - l2 / rapport / 2, l: l2, h: l2 / rapport }, 600);
		}
	}

	// ---------------------------------------------------------------- lecture : position dans la distribution
	function distribution(valeurs) {
		const v = Object.values(valeurs ?? {})
			.map((x) => x.v)
			.filter((x) => typeof x === 'number')
			.sort((a, b) => a - b);
		const q = (p) => v[Math.min(v.length - 1, Math.max(0, Math.round(p * (v.length - 1))))];
		return v.length ? { min: v[0], q1: q(0.25), med: q(0.5), q3: q(0.75), max: v[v.length - 1], n: v.length } : null;
	}
	function position(slug) {
		const c = couches[slug];
		if (!c || echelle === 'departement') return null;
		const p = echelle === 'epci' ? c.epci : c;
		const v = p?.valeurs?.[t.code]?.v;
		const dist = distribution(p?.valeurs);
		if (!dist || typeof v !== 'number' || dist.max === dist.min) return null;
		const x = (n) => ((n - dist.min) / (dist.max - dist.min)) * 100;
		const qui = echelle === 'epci' ? 'des intercommunalités' : 'des communes';
		const cote = v > dist.q3 ? `au-dessus de la moitié centrale ${qui} du département` : v < dist.q1 ? `au-dessous de la moitié centrale ${qui} du département` : `dans la moitié centrale ${qui} du département`;
		return { v: x(v), q1: x(dist.q1), q3: x(dist.q3), med: x(dist.med), texte: cote };
	}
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
	// Communes soulignées sur la carte : les semblables, ou le périmètre d'un acteur montré depuis l'onglet « Acteurs ».
	const semblablesCodes = $derived(
		new Set(perimetre ? perimetre.codes : voirSemblables ? (d.semblables?.communes ?? []).map((c) => c.code) : [])
	);
	// Enjeux : ceux dont des repères s'écartent des territoires semblables d'abord ; l'ordre des questions, pas un rang.
	const enjeux = $derived(
		d.enjeuxCarte
			.map((e) => ({ ...e, hors: e.lignes.filter((l) => l.ecart), autres: e.lignes.filter((l) => !l.ecart) }))
			.sort((a, b) => b.hors.length - a.hors.length)
	);
	const ONGLETS = $derived(
		[
			{ id: 'profil', nom: 'Profil' },
			{ id: 'enjeux', nom: 'Enjeux', si: d.enjeuxCarte.length > 0 },
			{ id: 'lecture', nom: 'Lecture' },
			{ id: 'acteurs', nom: 'Acteurs', si: d.acteurs.length > 0 || Boolean(d.politiques) },
			{ id: 'lieux', nom: 'Lieux', si: Boolean(d.patrimoine) || lieuxIci.length > 0 }
		].filter((o) => o.si !== false)
	);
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

<section class="salle" aria-label="Carte et lecture de {t.nom}">
	<nav class="salle__modes" aria-label="Modes de lecture de la carte (touches 1 à {C.dimensions.length})">
		<p class="salle__rubrique">Lire la carte</p>
		<ul>
			{#each C.dimensions as m, i (m.id)}
				<li>
					<button type="button" class="salle__mode" aria-pressed={m.id === modeId} onclick={() => changerMode(m.id)}>
						<kbd aria-hidden="true">{i + 1}</kbd><span>{m.nom}</span>
					</button>
					{#if m.id === modeId}
						<ul class="salle__couches" aria-label="Couches : {m.nom}">
							{#each m.couches as c (c.slug)}
								<li>
									<button type="button" aria-pressed={c.slug === couche?.slug} onclick={() => changerCouche(c.slug)}>
										<i class="salle__glyphe salle__glyphe--{c.mode}" aria-hidden="true"></i>{c.titre}
									</button>
								</li>
							{/each}
						</ul>
					{/if}
				</li>
			{/each}
		</ul>
		<label class="salle__choix-mobile">
			<span class="sr-only">Couche</span>
			<select value={couche?.slug} onchange={(ev) => changerCouche(ev.currentTarget.value)}>
				{#each mode.couches as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
			</select>
		</label>
		<fieldset class="salle__calques">
			<legend>Calques</legend>
			<label><input type="checkbox" bind:checked={voirLimites} /> Limites des intercommunalités</label>
			<label><input type="checkbox" checked={voirLieux} onchange={(ev) => basculerLieux(ev.currentTarget.checked)} /> Lieux clés du patrimoine</label>
			{#if C.quartiers}<label><input type="checkbox" checked={voirQuartiers} onchange={(ev) => basculerQuartiers(ev.currentTarget.checked)} /> Quartiers (IRIS)</label>{/if}
		</fieldset>
	</nav>

	<div class="salle__carte at-carte" bind:this={conteneur} bind:clientWidth={largeurPx} bind:clientHeight={hauteurPx}>
		<!-- svelte-ignore a11y_no_noninteractive_tabindex, a11y_no_noninteractive_element_interactions : les flèches et +/− déplacent la carte ; les listes du panneau et de la page sont l'équivalent au clavier des clics -->
		<svg
			bind:this={svg}
			viewBox={vb}
			role="img"
			tabindex="0"
			aria-label="Carte de {t.nom}, par {niveau === 'epci' ? 'intercommunalité' : 'commune'} : {vueCouche?.titre ?? couche?.titre ?? 'sans couche'}{lieuxCarte && tousLieux.length ? ', avec les lieux clés du patrimoine' : ''}. Flèches pour déplacer, plus et moins ou la molette pour zoomer, L pour montrer ou cacher les lieux."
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
				{#each Object.entries(MAQUETTES) as [type, m] (type)}
					<g id="iso-{type}" transform="translate({m.dx.toFixed(1)} {m.dy.toFixed(1)})">
						{#each m.morceaux as [face, chemin], k (k)}<path class="iso-{face}" d={chemin} />{/each}
					</g>
				{/each}
			</defs>
			{#if fond}
				<g class="salle__communes">
					{#each communesVues as c (c.c)}
						{@const f = teinte(c)}
						<!-- De loin, le trait prend la couleur de l'aplat : les limites communales s'effacent. -->
						<path d={c.d} data-c={c.c} fill={f} style:stroke={niveau === 'epci' && !semblablesCodes.has(c.c) ? f : null} class:hors={niveau === 'commune' && parente !== null && c.e !== parente} class:semblable={semblablesCodes.has(c.c)} class:eteinte={perimetre !== null && !semblablesCodes.has(c.c)} />
					{/each}
				</g>
			{:else if C.voisinage.length}
				<g class="salle__communes salle__communes--attente">
					{#each C.voisinage as c (c.c)}<path d={c.d} class:hors={!membre(c)} />{/each}
				</g>
			{:else}
				<image href={lienApercu('situation')} x="0" y="0" width={C.largeur} height={C.hauteur} />
			{/if}
			{#if voirQuartiers && quartiers && qc}
				<g class="salle__quartiers" transform="matrix({quartiers.transformation[0]} 0 0 {quartiers.transformation[0]} {quartiers.transformation[1]} {quartiers.transformation[2]})">
					{#each quartiers.quartiers as q (q.c)}
						{@const v = qc.valeurs[q.c]}
						<path d={q.d} data-q={q.c} fill={v && 'k' in v ? `var(${qc.classes[v.k].teinte})` : 'url(#s-hachure-absent)'} vector-effect="non-scaling-stroke" />
					{/each}
				</g>
			{/if}
			{#if fond}
				{#if voirLimites || niveau === 'epci'}<path class="salle__limite-epci" class:forte={niveau === 'epci'} d={fond.epci} vector-effect="non-scaling-stroke" />{/if}
				<path class="salle__limite-dep" d={fond.departement} vector-effect="non-scaling-stroke" />
				{#each cercles as s (s.c)}<circle class="salle__cercle" cx={s.x} cy={s.y} r={s.r} data-c={parEpci ? fond.communes.find((c) => c.e === s.c)?.c : s.c} vector-effect="non-scaling-stroke" />{/each}
				{#if echelle === 'commune' && parente && fond.contours_epci?.[parente]}<path class="salle__parente" d={fond.contours_epci[parente]} vector-effect="non-scaling-stroke" />{/if}
				{#if echelle === 'commune' && parCode.get(t.code)}<path class="salle__propre" d={parCode.get(t.code).d} vector-effect="non-scaling-stroke" />
				{:else if echelle === 'epci' && fond.contours_epci?.[t.code]}<path class="salle__propre" d={fond.contours_epci[t.code]} vector-effect="non-scaling-stroke" />{/if}
				{#if survol?.type === 'epci' && fond.contours_epci?.[survol.e.c]}<path class="salle__survol" d={fond.contours_epci[survol.e.c]} vector-effect="non-scaling-stroke" />
				{:else if survol?.type === 'commune'}<path class="salle__survol" d={survol.c.d} vector-effect="non-scaling-stroke" />{/if}
			{/if}
			{#if affiches.points.length || affiches.icones.length}
				<g class="salle__lieux">
					{#each affiches.points as l (l.id)}<circle class="salle__point toit-{toit(l.p)}" cx={l.x} cy={l.y} r={2 / pxPalier} data-l={l.id} />{/each}
					{#each affiches.icones as l (l.id)}
						<g class="salle__lieu toit-{toit(l.p)}" class:choisi={lieuChoisi?.id === l.id} class:survole={survol?.lieu?.id === l.id} data-l={l.id} transform="translate({l.x} {l.y}) scale({echelleIcone.toFixed(4)})">
							<ellipse class="salle__ombre" cx="0" cy="-2.5" rx="9.5" ry="4" />
							<use href="#iso-{l.type}" />
						</g>
					{/each}
				</g>
			{/if}
			{#each etiquettes as e (e.c)}
				<text class="salle__nom" class:principale={e.principale} class:salle__nom--epci={e.epci} x={e.x} y={e.y} font-size={e.taille}>{e.n}</text>
			{/each}
		</svg>

		<div class="salle__outils at-outils at-flottant">
			<button type="button" aria-label="Agrandir" onclick={() => zoomer(1.6)}>+</button>
			<button type="button" aria-label="Réduire" onclick={() => zoomer(1 / 1.6)}>−</button>
			<button type="button" aria-label="Revenir au cadre de {t.nom}" title="Revenir au cadre de {t.nom}" onclick={() => voler(cible)}>⌖</button>
			<button type="button" class="salle__bouton-lieux" aria-pressed={voirLieux} aria-label="Lieux du patrimoine sur la carte" title={voirLieux ? 'Cacher les lieux du patrimoine (L)' : 'Montrer les lieux du patrimoine (L)'} onclick={() => basculerLieux()}>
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
						<li>{#if f.courant || !f.slug}<b aria-current={f.courant ? 'page' : undefined}>{f.nom}</b>{:else}<a href={lienGarde(f.niveau, f.slug)}>{f.nom}</a>{/if}</li>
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
			<div class="salle__fiche-survol at-flottant" class:a-gauche={ficheAGauche} style:top={ficheAGauche ? `${hautRepere + 20}px` : null} aria-hidden="true">
				{#if survol.type === 'lieu'}
					<p class="salle__fiche-rang">Lieu clé · {parCode.get(survol.lieu.c)?.n}</p>
					<b class="salle__fiche-nom">{survol.lieu.n}</b>
					<span>{libelleLieu(survol.lieu)}</span>
					<small class="salle__fiche-action">Cliquer pour sa fiche dans le panneau</small>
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
					{#if vueCouche}
						<span class="salle__fiche-couche">{vueCouche.titre}{ensemble && !parEpci ? ` · ${survol.c.n}` : ''}</span>
						<b class="num salle__fiche-valeur">{#if v?.t !== undefined}{v.t} <small>{donnees.unite}</small>{#if v.o}<small class="salle__origine">{v.o}</small>{/if}{:else}{v?.m ?? (donnees ? 'non disponible' : '…')}{/if}</b>
					{/if}
					<small class="salle__fiche-action">{survol.href ? `Cliquer pour ouvrir ${ensemble ? "l'intercommunalité" : 'la commune'}` : 'Territoire de cette page'}</small>
				{/if}
			</div>
		{/if}

		<div class="salle__legende at-flottant" class:repliee={!legendeOuverte}>
			{#if vueCouche}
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
			{#if lieuxCarte && tousLieux.length && legendeOuverte}
				<p class="salle__legende-lieux">
					<span><i class="toit-classe"></i>classé</span><span><i class="toit-inscrit"></i>inscrit</span><span><i class="toit-musee"></i>musée de France</span>
				</p>
			{/if}
		</div>
	</div>

	<aside class="salle__panneau" aria-label="Lecture de {t.nom}">
		<div class="salle__onglets" role="tablist" aria-label="Panneau">
			{#each ONGLETS as o (o.id)}
				<button type="button" role="tab" id="onglet-{o.id}" aria-selected={onglet === o.id} aria-controls="volet-{o.id}" onclick={() => ouvrirOnglet(o.id)}>{o.nom}</button>
			{/each}
		</div>

		<div class="salle__volet" role="tabpanel" id="volet-{volet}" aria-labelledby="onglet-{volet}">
			{#if volet === 'profil'}
				{@const pr = d.profil}
				{#if pr.identite.length}
					<dl class="salle__identite">
						{#each pr.identite as x (x.slug)}
							<div>
								<dt>{x.libelle}</dt>
								<dd>
									<button type="button" class="salle__vers-carte" aria-pressed={vueCouche?.slug === x.slug} title="Voir sur la carte" onclick={() => montrerCouche(x.slug)}>
										{#if x.couleur}<i style:background={x.couleur} aria-hidden="true"></i>{/if}<span>{x.texte}</span>
									</button>
								</dd>
							</div>
						{/each}
					</dl>
					<p class="salle__source">
						{#each [...new Map(pr.identite.map((x) => [[x.source, x.periode].filter(Boolean).join(', '), x.source])).entries()] as [texte, source], i (texte)}{i ? ' · ' : ''}<Provenance famille={fam(source)} familles={d.provenances?.familles} /> {texte}{/each}
					</p>
				{/if}
				{#if !pr.groupe && d.resume?.length}
					<p class="salle__resume serif">{d.resume.join(' ')}</p>
					<p class="legende">Texte composé par des modèles de phrases à partir des indicateurs de cette fiche.</p>
				{/if}
				{#if pr.groupe}
					<h3 class="salle__titre">Ce qui le distingue</h3>
					<p class="legende">Face à son groupe de comparaison : {pr.groupe.nom.charAt(0).toLowerCase() + pr.groupe.nom.slice(1)}{pr.groupe.taille ? ` (${nombre(pr.groupe.taille)})` : ''}. Hors de la moitié centrale du groupe, du plus net au moins net.</p>
					{#if pr.lignes.length}
						<ul class="salle__ecarts">
							{#each tousEcarts ? pr.lignes : pr.lignes.slice(0, 8) as l (l.id)}
								<li>
									<button type="button" class="salle__ecart" aria-pressed={Boolean(l.couche) && vueCouche?.slug === l.couche} disabled={!l.couche} title={l.couche ? 'Voir sur la carte' : 'Pas de carte pour ce repère'} onclick={() => montrerCouche(l.couche)}>
										<span class="salle__ecart-tete">
											<span class="salle__sens" class:haut={l.haut}>{l.haut ? 'Plus haut' : 'Plus bas'}</span>
											<span class="salle__ecart-titre">{l.libelle}</span>
											<b class="num">{l.valeur} <small>{l.unite}</small></b>
										</span>
										<span class="position" role="img" aria-label={l.texte}>
											<i class="position__centre" style:left="{l.barre.q1}%" style:width="{Math.max(1, l.barre.q3 - l.barre.q1)}%"></i>
											<i class="position__mediane" style:left="{l.barre.med}%"></i>
											<i class="position__valeur" style:left="{l.barre.v}%"></i>
										</span>
										<small class="legende">{l.texte}</small>
									</button>
								</li>
							{/each}
						</ul>
						{#if pr.lignes.length > 8}
							<button type="button" class="lien" aria-expanded={tousEcarts} onclick={() => (tousEcarts = !tousEcarts)}>{tousEcarts ? 'Ne garder que les huit plus nets' : `Voir les ${pr.lignes.length - 8} autres écarts`}</button>
						{/if}
					{:else}
						<p>Aucun repère hors de la moitié centrale du groupe.</p>
					{/if}
					<p class="legende">{pr.norme} autre{pr.norme > 1 ? 's' : ''} repère{pr.norme > 1 ? 's' : ''} dans la moitié centrale du groupe. Barre : la zone claire est la moitié centrale du groupe, le trait sa médiane, le point la valeur ici. Aucun rang n'est publié.</p>
				{/if}
				{#if d.semblables}
					<h3 class="salle__titre">Communes semblables du département</h3>
					<p class="legende">{d.semblables.groupe}. Même taille et même densité.</p>
					<p><button type="button" class="at-btn at-btn--secondaire" aria-pressed={voirSemblables} onclick={basculerSemblables}>{voirSemblables ? 'Ne plus les souligner' : `Souligner les ${d.semblables.communes.length} communes sur la carte`}</button></p>
					{#if voirSemblables}
						<ul class="salle__semblables">
							{#each d.semblables.communes as c (c.code)}<li><a href={lienGarde('commune', c.slug)}>{c.nom}</a></li>{/each}
						</ul>
					{/if}
					{#if t.groupe_lien}<p><a href={resolve('/groupes/[slug]', { slug: t.groupe_lien }) + '/'}>Tout le groupe de comparaison</a></p>{/if}
				{/if}
			{:else if volet === 'enjeux'}
				<p class="legende">Chaque question croise des repères de thèmes différents, situés parmi les territoires semblables. Ce qui s'en écarte vient d'abord ; un clic le montre sur la carte.</p>
				{#each enjeux as e (e.id)}
					<section class="salle__enjeu" class:calme={!e.hors.length}>
						<h3 class="salle__titre">{e.titre}</h3>
						<p class="salle__question">{e.question}</p>
						<p class="salle__bilan">{e.bilan}</p>
						{#if e.hors.length}
							<ul class="salle__reperes">
								{#each e.hors as l (l.id)}
									<li>
										<button type="button" class="salle__vers-carte" aria-pressed={Boolean(l.couche) && vueCouche?.slug === l.couche} disabled={!l.couche} onclick={() => montrerCouche(l.couche)}><span>{l.texte}</span></button>
										{#if lienRepere(l.id)}<a class="salle__detail" href={lienRepere(l.id)} aria-label="Détail : {l.texte}">Détail</a>{/if}
									</li>
								{/each}
							</ul>
						{/if}
						{#if e.autres.length}
							<details class="salle__autres">
								<summary>{e.autres.length} autre{e.autres.length > 1 ? 's' : ''} repère{e.autres.length > 1 ? 's' : ''}</summary>
								<ul class="salle__reperes">
									{#each e.autres as l (l.id)}
										<li>
											<button type="button" class="salle__vers-carte" aria-pressed={Boolean(l.couche) && vueCouche?.slug === l.couche} disabled={!l.couche} onclick={() => montrerCouche(l.couche)}><span>{l.texte}</span></button>
										</li>
									{/each}
								</ul>
							</details>
						{/if}
					</section>
				{/each}
				{#if d.semblables?.projets?.length}
					{@const s = d.semblables}
					<h3 class="salle__titre">Ce que des communes semblables ont financé</h3>
					<ul class="salle__projets">
						{#each s.projets as p, i (i)}
							<li>
								<span class="salle__projet-annee num">{p.annee}</span>
								<span><a href={lienGarde('commune', p.slug)}>{p.commune}</a> · {p.intitule}<small>{p.dispositif}{p.subvention_texte ? ` · ${p.subvention_texte} € de subvention` : ''}</small></span>
							</li>
						{/each}
					</ul>
					<p class="salle__source">
						{s.projets_source_nom ?? 'DGCL'}, dotations de soutien à l'investissement · {s.projets_periode?.replace('-', ' à ')} ·
						{s.projets_total} projets chez {s.projets_communes} communes semblables ; les plus récents, par exercice puis par commune, jamais par montant.
					</p>
				{/if}
				<p class="legende">Choix des repères et modèles de phrases provisoires, à valider. Aucune note ni classement.</p>
			{:else if volet === 'lecture'}
				<p class="surtitre">{mode.nom}</p>
				<p class="salle__question">{mode.question}</p>
				<ul class="salle__lecture">
					{#each mode.couches as c (c.slug)}
						{@const pos = position(c.slug)}
						{@const def = ouverte === c.slug ? definitionDe(c) : null}
						<li class:active={c.slug === couche?.slug}>
							<button type="button" class="salle__lecture-titre" aria-pressed={c.slug === couche?.slug} onclick={() => changerCouche(c.slug)}>{c.titre}</button>
							<button type="button" class="salle__qmark" aria-expanded={ouverte === c.slug} aria-label="Définition et calcul : {c.titre}" onclick={() => { ouverte = ouverte === c.slug ? null : c.slug; ouvrirDefinitions(); }}>?</button>
							<b class="num salle__valeur" class:serif={fam(c.ici?.source ?? couches[c.slug]?.source) === 'statistique'}>
								{#if c.ici && (c.ici.etat === 'valeur' || c.ici.etat === 'zero')}{c.ici.texte} <small>{c.unite}</small>{:else if c.ici}<span class="etat">{ETATS_COURTS[c.ici.etat] ?? c.ici.etat}</span>{:else if couches[c.slug]?.valeurs?.[t.code]?.t}{couches[c.slug].valeurs[t.code].t} <small>{c.unite}</small>{:else}<span class="etat">—</span>{/if}
							</b>
							{#if pos}
								<span class="position" role="img" aria-label={pos.texte}>
									<i class="position__centre" style:left="{pos.q1}%" style:width="{Math.max(1, pos.q3 - pos.q1)}%"></i>
									<i class="position__mediane" style:left="{pos.med}%"></i>
									<i class="position__valeur" style:left="{pos.v}%"></i>
								</span>
								<small class="legende">{pos.texte}</small>
							{:else if echelle === 'departement' && couches[c.slug]?.epci}
								<small class="legende">Sur la carte : par intercommunalité.</small>
							{/if}
							<small class="salle__source"><Provenance famille={fam(c.ici?.source ?? couches[c.slug]?.source)} familles={d.provenances?.familles} /> {[echelle !== 'departement' && c.ici?.departement ? `${d.departement.nom} : ${c.ici.departement} ${c.unite}` : null, c.ici?.source ?? couches[c.slug]?.source, (c.ici?.periode ?? c.periode)?.replace('-', ' à ')].filter(Boolean).join(' · ')}</small>
							{#if ouverte === c.slug}
								<div class="definition" role="note">
									{#if !definitions}<p>…</p>{:else}
										{#if def?.texte}<p>{def.texte}</p>{/if}
										{#if def?.calcul}<p><b>Calcul :</b> {def.calcul}</p>{/if}
										{#each def?.methode?.slice(1) ?? [] as m, k (k)}<p class="legende">{m}</p>{/each}
										{#if c.fiche}<p class="legende"><a href={lienIndicateur(c.fiche)}>Fiche de l'indicateur</a></p>{/if}
									{/if}
								</div>
							{/if}
						</li>
					{/each}
				</ul>
				<p class="legende">Repère : la barre montre les communes du département ; le trait, leur médiane ; la zone claire, leur moitié centrale. Aucun rang n'est publié.</p>
			{:else if volet === 'acteurs'}
				{#if d.politiques && d.acteurs.length}
					<div class="salle__sous-vues" role="group" aria-label="Lecture des acteurs">
						<button type="button" aria-pressed={sousVue === 'politiques'} onclick={() => (sousVue = 'politiques')}>Par politique publique</button>
						<button type="button" aria-pressed={sousVue === 'elus'} onclick={() => (sousVue = 'elus')}>Élus</button>
					</div>
				{/if}
				{#if perimetre}
					<p class="salle__perimetre">
						<span>Souligné sur la carte : {perimetre.nom}</span>
						<button type="button" class="lien" onclick={() => (perimetre = null)}>Effacer</button>
					</p>
				{/if}
				{#if d.politiques && (sousVue === 'politiques' || !d.acteurs.length)}
					{#if chaines && communActeurs}
						<ChaineActeurs x={chaines} commun={communActeurs} lien={lienGarde} montrer={montrerPerimetre} {perimetre} />
					{:else}
						<p class="legende">Chargement des acteurs…</p>
					{/if}
				{:else}
				{#each d.acteurs as v (v.id)}
					<section class="salle__acteurs">
						<h3 class="salle__titre">{v.titre}</h3>
						{#if v.lecture && !v.lignes.length}<p class="legende">{v.lecture}</p>{/if}
						{#if v.majorite}
							<p class="salle__majorite">
								<i style:background={v.majorite.couleur} aria-hidden="true"></i>
								<span><small>Conseil municipal élu en 2026, nuance la plus représentée</small>{v.majorite.libelle}{v.majorite.nuance ? ` (${v.majorite.nuance})` : ''} · {v.majorite.elus} des {v.majorite.total} élus</span>
							</p>
						{/if}
						<ul>
							{#each v.lignes as l, i (i)}
								<li>
									<span class="salle__fonction">{l.libelle}</span>
									{#if l.personnes?.length}
										{@const dates = personnes(l.valeur_texte)}
										<span class="salle__personnes">
											{#each l.personnes as p, k (k)}
												<span class="salle__personne">
													<span class="salle__initiales" class:nuancee={p.couleur} style:--nuance={p.couleur} aria-hidden="true">{personnes(p.nom)[0].initiales}</span>
													<span>
														{p.nom}{#if l.personnes.length === 1 && dates[0]?.depuis}<small>depuis le {dates[0].depuis}</small>{/if}
														{#if p.libelle}<small class="salle__nuance"><i style:background={p.couleur ?? 'transparent'} aria-hidden="true"></i>{p.libelle}{p.nuance ? ` (${p.nuance})` : ''}</small>
														{:else}<small class="salle__nuance">nuance non retrouvée dans les résultats chargés</small>{/if}
													</span>
												</span>
											{/each}
										</span>
									{:else if PERSONNES.has(v.id) && l.valeur_texte && l.valeur_texte !== 'non renseigné'}
										<span class="salle__personnes">
											{#each personnes(l.valeur_texte) as p, k (k)}
												<span class="salle__personne"><span class="salle__initiales" aria-hidden="true">{p.initiales}</span><span>{p.nom}{#if p.depuis}<small>depuis le {p.depuis}</small>{/if}</span></span>
											{/each}
										</span>
									{:else}
										<span>{l.valeur_texte}</span>
									{/if}
								</li>
							{/each}
						</ul>
						{#each v.notes ?? [] as n, k (k)}<p class="legende">{n}</p>{/each}
						{#if v.source}<p class="salle__source">{v.source}</p>{/if}
					</section>
				{/each}
				{#if famillesVues.length}
					<p class="salle__familles" aria-label="Couleurs des nuances">
						{#each famillesVues as f (f.libelle)}<span><i style:background={f.couleur} aria-hidden="true"></i>{f.libelle}</span>{/each}
					</p>
				{/if}
				<p class="legende">
					Noms et fonctions tels que les publie le Répertoire national des élus ; ni âge ni profession. Nuance : celle que le ministère de l'Intérieur
					a attribuée à l'élection, avec son libellé ; la couleur regroupe les nuances en grandes familles (regroupement du prototype, à valider).
					Initiales au lieu de photos : l'Assemblée nationale et le Sénat soumettent la reproduction des portraits officiels à leur accord préalable.
				</p>
				{/if}
			{:else if volet === 'lieux'}
				{@const s = d.patrimoine?.synthese}
				{#if s}
					<p class="salle__chiffres">
						<span><b class="num">{s.classes}</b> classé{s.classes > 1 ? 's' : ''}</span>
						<span><b class="num">{s.inscrits}</b> inscrit{s.inscrits > 1 ? 's' : ''}</span>
						<span><b class="num">{s.musees}</b> musée{s.musees > 1 ? 's' : ''} de France</span>
					</p>
					{#if s.non_places}<p class="legende">{s.non_places} lieu{s.non_places > 1 ? 'x' : ''} de la notice non placé{s.non_places > 1 ? 's' : ''} : coordonnées absentes ou hors de leur commune déclarée.</p>{/if}
				{/if}
				{#if lieuChoisi}
					{@const ph = photos?.mentions?.[lieuChoisi.id]}
					{#if ph}
						{@const [nomLicence, adresseLicence] = photos.licences[ph[1]]}
						<figure class="salle__photo">
							<img src={resolve('/photos/[ref].jpg', { ref: lieuChoisi.id })} alt={lieuChoisi.n} width="480" height="320" loading="lazy" decoding="async" />
							<figcaption>
								Photo : {ph[0]} ·
								{#if adresseLicence}<a href={adresseLicence} rel="license external noopener">{nomLicence}</a>{:else}{nomLicence}{/if}
								· <a href={ph[2].startsWith('http') ? ph[2] : photos.page + ph[2]} rel="external noopener">Wikimedia Commons</a>
							</figcaption>
						</figure>
					{/if}
					<article class="salle__fiche-lieu">
						<svg viewBox="-16 -26 32 30" width="64" height="60" aria-hidden="true" class="toit-{toit(lieuChoisi.p)}"><use href="#iso-{lieuChoisi.type}" /></svg>
						<div>
							<h3>{lieuChoisi.n}</h3>
							<p>{libelleLieu(lieuChoisi)}</p>
							<p class="legende">{parCode.get(lieuChoisi.c)?.n}{lieuChoisi.maj ? ` · notice mise à jour le ${lieuChoisi.maj.split('-').reverse().join('/')}` : ''}</p>
							<p><a href={lienNotice(lieuChoisi)} rel="external noopener">Notice sur la plateforme du patrimoine (POP)</a></p>
						</div>
					</article>
				{/if}
				{#if lieuxIci.length}
					<ul class="salle__lieux-liste">
						{#each lieuxIci.slice(0, lieuxMontres) as l (l.id)}
							<li>
								<button type="button" class:choisi={lieuChoisi?.id === l.id} onclick={() => choisirLieu(l)}>
									<svg viewBox="-16 -26 32 30" width="30" height="28" aria-hidden="true" class="toit-{toit(l.p)}"><use href="#iso-{l.type}" /></svg>
									<span>{l.n}<small>{echelle === 'commune' ? '' : `${parCode.get(l.c)?.n} · `}{libelleLieu(l)}</small></span>
								</button>
							</li>
						{/each}
					</ul>
					{#if lieuxIci.length > lieuxMontres}<button type="button" class="at-btn at-btn--discret" onclick={() => (lieuxMontres += 60)}>Voir {Math.min(60, lieuxIci.length - lieuxMontres)} lieux de plus, sur {lieuxIci.length}</button>{/if}
				{:else if d.patrimoine?.lieux?.length}
					<ul class="salle__lieux-liste">
						{#each d.patrimoine.lieux as l (l.id)}<li><a href={l.lien} rel="external noopener">{l.nom}</a> <small class="legende">{l.type_libelle} · {l.protection}{l.siecle ? ` · ${l.siecle}` : ''}</small></li>{/each}
					</ul>
				{/if}
				<p class="salle__source">
					{#each d.patrimoine?.sources ?? lieux?.sources ?? [] as src, i (i)}{i ? ' ; ' : ''}{src.producteur}, {src.nom}{src.acquis_le ? `, fichier du ${src.acquis_le.split('-').reverse().join('/')}` : ''}{/each}.
					Placés à leurs coordonnées, contrôlées contre la commune déclarée ; pictogramme selon le type d'édifice nommé par la notice, pas une représentation de l'édifice.
				</p>
			{/if}
		</div>
	</aside>
</section>

<style>
	/* Styles de la carte d'accueil : propres au composant, hors de la feuille commune (poids des autres pages, H2). */
.salle {
	--salle-neutre: #e8e4da;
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
.salle__point {
	fill: var(--toit);
	stroke: var(--surface);
	stroke-width: 0.6px;
	vector-effect: non-scaling-stroke;
	cursor: pointer;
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
	display: flex;
	flex-wrap: wrap;
	gap: 4px 12px;
	padding-top: 6px;
	border-top: 1px solid var(--filet);
	color: var(--encre-2);
}
.salle__legende-lieux span {
	display: inline-flex;
	align-items: center;
	gap: 5px;
}
.salle__legende-lieux i {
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
.salle__sous-vues button {
	flex: 1;
	min-height: 34px;
	border: 0;
	background: var(--surface);
	color: var(--encre-2);
	font: 600 13px var(--font-sans);
	cursor: pointer;
}
.salle__sous-vues button + button {
	border-left: 1px solid var(--filet);
}
.salle__sous-vues button[aria-pressed='true'] {
	background: var(--encre);
	color: var(--surface);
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
.salle__phrases {
	margin: 0;
	padding-left: 18px;
}
.salle__phrases li {
	margin-bottom: 4px;
}
.salle__essentiel {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 8px;
	margin: 0;
	padding: 0;
	list-style: none;
}
.salle__essentiel li {
	display: flex;
	flex-direction: column;
	gap: 2px;
	padding: 8px 10px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	background: var(--papier);
}
.salle__essentiel b {
	font-size: 17px;
	line-height: 1.2;
}
.salle__essentiel small {
	font-weight: 400;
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
.salle__lecture li {
	display: grid;
	grid-template-columns: minmax(0, 1fr) auto;
	gap: 2px 8px;
	padding: 10px 0 10px 10px;
	border-bottom: 1px solid var(--filet);
	box-shadow: inset 2px 0 0 transparent;
	transition: box-shadow 0.2s;
}
.salle__lecture li.active {
	box-shadow: inset 2px 0 0 var(--terre);
}
.salle__lecture li > :not(.salle__lecture-titre):not(.salle__qmark) {
	grid-column: 1 / -1;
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
.salle__valeur small {
	font-size: 13px;
	font-weight: 400;
	color: var(--encre-2);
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
.salle__personne small {
	display: block;
	font-size: 12px;
	color: var(--encre-3);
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
.salle__nuance i,
.salle__majorite i,
.salle__familles i {
	flex: none;
	width: 9px;
	height: 9px;
	border-radius: 2px;
	box-shadow: inset 0 0 0 1px rgba(20, 33, 61, 0.18);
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
.salle__majorite i {
	width: 14px;
	height: 14px;
}
.salle__majorite small {
	display: block;
	font-weight: 400;
	font-size: 12px;
	color: var(--encre-3);
}
.salle__familles {
	display: flex;
	flex-wrap: wrap;
	gap: 4px 14px;
	font-size: 12.5px;
	color: var(--encre-2);
}
.salle__familles span {
	display: inline-flex;
	align-items: center;
	gap: 6px;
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
.salle__identite dt {
	font-size: 12.5px;
	color: var(--encre-3);
}
.salle__identite dd {
	margin: 0;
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
.salle__vers-carte:hover:not(:disabled),
.salle__vers-carte[aria-pressed='true'] {
	background: var(--surface-sourde);
}
.salle__vers-carte:disabled {
	cursor: default;
}
.salle__vers-carte i {
	flex: none;
	width: 10px;
	height: 10px;
	border-radius: 2px;
	transform: translateY(1px);
}
.salle__ecarts {
	list-style: none;
	margin: 8px 0;
	padding: 0;
	display: grid;
	gap: 4px;
}
.salle__ecart {
	display: grid;
	gap: 4px;
	width: 100%;
	padding: 8px 10px;
	border: 1px solid var(--filet);
	border-radius: var(--rayon-m);
	background: var(--surface);
	color: var(--encre);
	font: inherit;
	text-align: left;
	cursor: pointer;
}
.salle__ecart:hover:not(:disabled),
.salle__ecart[aria-pressed='true'] {
	border-color: var(--encre-3);
}
.salle__ecart[aria-pressed='true'] {
	box-shadow: inset 3px 0 0 var(--encre);
}
.salle__ecart:disabled {
	cursor: default;
}
.salle__ecart-tete {
	display: flex;
	gap: 8px;
	align-items: baseline;
}
.salle__ecart-titre {
	flex: 1;
	font-size: 14px;
}
.salle__sens {
	flex: none;
	padding: 0 6px;
	border-radius: var(--rayon-pilule);
	background: var(--surface-sourde);
	color: var(--encre-2);
	font-size: 11.5px;
	font-weight: 600;
}
.salle__sens.haut {
	background: var(--encre);
	color: var(--surface);
}
.salle__enjeu {
	padding: 10px 0 12px;
	border-bottom: 1px solid var(--filet);
}
.salle__enjeu.calme .salle__titre {
	color: var(--encre-2);
}
.salle__bilan {
	margin: 4px 0;
	font-size: 13px;
	font-weight: 600;
}
.salle__reperes {
	list-style: none;
	margin: 6px 0 0;
	padding: 0;
	display: grid;
	gap: 6px;
	font-size: 13.5px;
}
.salle__reperes li {
	display: flex;
	gap: 8px;
	align-items: baseline;
	justify-content: space-between;
}
.salle__detail {
	flex: none;
	font-size: 12.5px;
}
.salle__autres summary {
	margin-top: 6px;
	font-size: 13px;
	color: var(--encre-3);
	cursor: pointer;
}
.salle__semblables {
	display: flex;
	flex-wrap: wrap;
	gap: 6px;
	margin: 6px 0 0;
	padding: 0;
	list-style: none;
}
.salle__semblables a {
	display: inline-flex;
	align-items: center;
	min-height: 30px;
	padding: 0 11px;
	border: 1px solid var(--filet-fort);
	border-radius: var(--rayon-pilule);
	color: var(--encre);
	font-size: 13px;
	text-decoration: none;
}
.salle__semblables a:hover {
	border-color: var(--encre);
}
.salle__projets {
	margin: 0;
	padding: 0;
	list-style: none;
}
.salle__projets li {
	display: grid;
	grid-template-columns: 40px minmax(0, 1fr);
	gap: 8px;
	padding: 7px 0;
	border-bottom: 1px solid var(--filet);
}
.salle__projets small {
	display: block;
	color: var(--encre-3);
}
.salle__projet-annee {
	font-weight: 700;
	color: var(--encre-2);
}
.salle__chiffres {
	display: flex;
	flex-wrap: wrap;
	gap: 6px 18px;
	margin: 0 0 6px;
	color: var(--encre-2);
}
.salle__chiffres b {
	font: 600 24px/1.1 var(--font-serif);
	color: var(--encre);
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
.salle__lieux-liste button:hover,
.salle__lieux-liste button.choisi {
	background: var(--action-fond);
}
.salle__lieux-liste small {
	display: block;
	font-size: 12px;
	color: var(--encre-3);
}

/* Écran moyen : les modes passent en bandeau au-dessus, la carte et le panneau restent côte à côte. */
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
	.salle__couches {
		display: none;
	}
	.salle__modes > ul {
		display: flex;
		gap: 4px;
		width: 100%;
		overflow-x: auto;
		scrollbar-width: none;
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
	.salle__choix-mobile select {
		width: 100%;
		min-height: 40px;
		font: inherit;
	}
	.salle__calques {
		display: flex;
		flex-wrap: wrap;
		gap: 0 14px;
		margin: 0;
		padding: 0;
		border: 0;
	}
	.salle__calques legend {
		display: none;
	}
}
/* Téléphone : une colonne ; la carte, puis le panneau, qui suit la page au lieu de défiler à part. */
@media (max-width: 760px) {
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
