<script module>
	// Ce qui survit d'une page de territoire à l'autre : le fond, les planches déjà lues, la planche et les registres
	// choisis, et le dernier cadre de la caméra, pour glisser d'une échelle à l'autre au lieu de recharger une carte.
	// Rien n'est écrit chez le visiteur (RG31) : cette mémoire disparaît avec l'onglet.
	const memoire = { fond: null, tactique: {}, camera: null, planche: null, actifs: null, onglet: null };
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
	// Carte tactique de l'onglet « Territoire » (demandes de T des 17 et 18 novembre ; décision 42) : une problématique
	// (« planche ») posée sur la carte, lue en six registres reliés entre eux. Les acteurs sont des pièces placées à leur
	// siège : la forme dit la famille, la couleur de l'anneau le rôle dans la problématique, le monogramme qui c'est.
	// Désigner une pièce, un lieu, une ligne ou une date allume tout ce qui y est relié, sur la carte et dans le panneau.
	// La plateforme rapproche, l'agent conclut : aucune note, aucun classement (RG20), aucune prévision. Chaque élément
	// porte sa source ; ce qui manque est écrit « à charger ». Rien de personnel (RG31) : les élus sont nommés par leur
	// fonction, avec des initiales au lieu de photos (décision 13).
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { onDestroy, onMount, untrack } from 'svelte';
	import { lienSource, lienTerritoire } from '../liens.js';

	let { t, d } = $props();

	const DOSSIERS = { commune: 'communes', epci: 'intercommunalites', departement: 'departements' };
	const ORDRE_ROLES = ['competent', 'decide', 'met_en_oeuvre', 'finance', 'controle'];
	const ROLES_COURTS = { competent: 'Compétent', decide: 'Délibère', met_en_oeuvre: 'Met en œuvre', finance: 'Finance', controle: 'Contrôle' };
	const FAMILLES = {
		etat: 'État et ses services',
		region: 'Région',
		departement: 'Département',
		epci: 'Intercommunalité',
		commune: 'Commune',
		syndicat: 'Syndicat, pôle, groupement',
		consulaire: 'Chambre consulaire',
		service: 'Service public',
		association: 'Association, organisation',
		entreprise: 'Entreprise'
	};
	const COLLECTIVITES = ['region', 'departement', 'epci', 'commune'];
	const SECONDAIRES = ['entreprise', 'association', 'service', 'consulaire'];
	const TYPES_LIEUX = {
		etablissement: 'Établissement',
		gare: 'Gare',
		arret: 'Arrêt de transport public',
		friche: 'Friches potentielles',
		risque: 'Risques recensés'
	};
	const MARGES = { commune: 0.35, epci: 0.08, departement: 0.03 };
	// Zone de la carte où les pièces se posent : la question en haut, le fil d'enquête en bas, les boutons à droite.
	const ZONE = { g: 30, d: 64, h: 96, b: 52 };
	const MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre'];
	const ICONES = {
		territoire: '<path d="M1.5 12.5 5.5 5l3 4.5 2-2.5 3.5 5.5z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>',
		acteurs: '<circle cx="5" cy="6" r="2.3" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="11" cy="6" r="2.3" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M1.5 13c.6-2.4 2-3.4 3.5-3.4s2.9 1 3.5 3.4M7.5 13c.6-2.4 2-3.4 3.5-3.4s2.9 1 3.5 3.4" fill="none" stroke="currentColor" stroke-width="1.3"/>',
		regles: '<path d="M4 1.8h6l2.5 2.5v9.9H4z" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M6 7h4.5M6 9.5h4.5M6 12h3" stroke="currentColor" stroke-width="1.2"/>',
		moyens: '<path d="M2.5 12.5 9 6M9 6l1.6-3.2 2.6 2.6L10 7z" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linejoin="round"/><circle cx="2.8" cy="12.3" r="1.4" fill="currentColor"/>',
		projets: '<path d="M3 13.5V3l9 3.2L3 9.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/>',
		calendrier: '<circle cx="8" cy="8" r="6" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M8 4.5V8l2.6 1.8" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>',
		rapprochements: '<circle cx="6" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="1.3"/><circle cx="10" cy="8" r="4" fill="none" stroke="currentColor" stroke-width="1.3"/>'
	};
	const dossier = $derived(DOSSIERS[t.type]);

	// ------------------------------------------------------------------------------------------- données
	let fond = $state(memoire.fond);
	let donnees = $state(memoire.tactique[untrack(() => t.slug)] ?? null);
	let echec = $state(false);
	let planche = $state(memoire.planche ?? 'economie');
	let actifs = $state(memoire.actifs ?? { territoire: true, acteurs: true, regles: true, moyens: true, projets: true, calendrier: true });
	let onglet = $state(memoire.onglet ?? 'situation');
	let sel = $state(null);
	let survol = $state(null);
	let survolCommune = $state(null);
	let survolEv = $state(null);
	let fil = $state([]);

	onMount(() => {
		if (!fond) demander('fond', resolve('/cartes/fond.json')).then((f) => (fond = memoire.fond = f));
	});
	$effect(() => {
		const s = t.slug;
		const dos = dossier;
		untrack(() => {
			sel = null;
			fil = [];
			echec = false;
			if (memoire.tactique[s]) {
				donnees = memoire.tactique[s];
				return;
			}
			donnees = null;
			demander(`tactique:${dos}:${s}`, resolve('/tactique/[dossier]/[slug].json', { dossier: dos, slug: s })).then((x) => {
				if (x) memoire.tactique[s] = x;
				if (t.slug !== s) return;
				donnees = x;
				echec = !x;
			});
		});
	});
	$effect(() => {
		memoire.planche = planche;
		memoire.actifs = { ...actifs };
		memoire.onglet = onglet;
	});

	const pl = $derived(donnees?.planches?.[planche] ?? null);
	const registres = $derived(donnees?.registres ?? []);
	const nomsRoles = $derived(donnees?.roles ?? {});
	const acteurs = $derived(donnees?.acteurs ?? {});
	const sources = $derived(donnees?.sources ?? {});
	const elements = $derived(new Map((pl?.elements ?? []).map((e) => [e.id, e])));
	const lieux = $derived(new Map((pl?.lieux ?? []).map((l) => [l.id, l])));
	const pieces = $derived(pl?.pieces ?? {});
	const rolesDe = (id) => ORDRE_ROLES.filter((r) => pieces[id]?.roles?.includes(r));
	const rolePrincipal = (id) => rolesDe(id)[0] ?? null;
	const actif = (registre) => registre === 'rapprochements' || !!actifs[registre];

	// ------------------------------------------------------------------------------------------- textes
	function nomCourt(a) {
		const n = (a?.nom ?? '').replace(/\s*\(.*?\)\s*/g, ' ').replace(/ - .*$/, '').trim();
		return n.length > 28 ? n.slice(0, 27) + '…' : n;
	}
	function dateFr(iso, precision) {
		const [a, m, j] = iso.split('-').map(Number);
		return precision === 'annee' ? String(a) : `${j === 1 ? '1er' : j} ${MOIS[m - 1]} ${a}`;
	}
	const initiales = (nom) =>
		nom
			.split(/\s+/)
			.filter(Boolean)
			.map((m) => m[0])
			.join('')
			.slice(0, 2)
			.toUpperCase();
	const nomDe = (id) => acteurs[id] ? nomCourt(acteurs[id]) : lieux.get(id)?.nom ?? (elements.get(id) ? resume(elements.get(id).texte) : id);
	const resume = (texte) => (texte.length > 60 ? texte.slice(0, 58) + '…' : texte);
	const listeSources = (src) => (src ? src.split(/\s*·\s*/).filter(Boolean) : []);
	const site = (url) => url.replace(/^https?:\/\//, '').replace(/\/$/, '');
	const lienPage = (page) => (page?.type && page?.slug ? lienTerritoire(page.type, page.slug) : null);

	// ------------------------------------------------------------------------------------------- relations
	// Ce qui est relié à l'objet désigné : ses éléments, ses acteurs, ses lieux, les acteurs liés par un lien déclaré
	// ou prévu par la loi. Les liens entre éléments sont réciproques dans le fichier publié.
	function voisins(id) {
		const s = new Set();
		if (!id || !pl) return s;
		s.add(id);
		const e = elements.get(id);
		if (e) {
			for (const x of e.liens ?? []) s.add(x);
			for (const x of e.acteurs ?? []) s.add(x);
		}
		const l = lieux.get(id);
		if (l) {
			for (const x of l.liens ?? []) {
				s.add(x);
				for (const a of elements.get(x)?.acteurs ?? []) s.add(a);
			}
		}
		if (pieces[id]) {
			for (const x of pieces[id].elements ?? []) s.add(x);
		}
		for (const x of pl.liens ?? []) {
			if (x.de === id) s.add(x.vers);
			if (x.vers === id) s.add(x.de);
		}
		return s;
	}
	const foyer = $derived(survol ?? sel);
	const relies = $derived(voisins(foyer));
	const relie = (id) => !foyer || relies.has(id);
	const perimetre = $derived(new Set((foyer && acteurs[foyer]?.perimetre) || []));

	function choisir(id, versOnglet = 'fiche') {
		sel = id;
		if (id) {
			fil = [...fil.filter((x) => x !== id), id].slice(-8);
			onglet = versOnglet;
		}
	}

	// ------------------------------------------------------------------------------------------- caméra
	let W = $state(960);
	let H = $state(600);
	let carteEl = $state(null);
	const cible = $derived.by(() => {
		if (donnees?.cadre) return donnees.cadre;
		const b = d?.carte?.cadre;
		if (!b) return [0, 0, d?.carte?.largeur ?? 1000, d?.carte?.hauteur ?? 1000];
		const m = MARGES[t.type] ?? 0.1;
		const w = Math.max(b[2] - b[0], 1);
		const h = Math.max(b[3] - b[1], 1);
		return [b[0] - w * m, b[1] - h * m, w * (1 + 2 * m), h * (1 + 2 * m)];
	});
	function cadrer([x, y, w, h], lw, lh) {
		const zl = Math.max(lw - ZONE.g - ZONE.d, 80);
		const zh = Math.max(lh - ZONE.h - ZONE.b, 80);
		const s = Math.min(zl / w, zh / h);
		const sx = ZONE.g + zl / 2;
		const sy = ZONE.h + zh / 2;
		return { s, cx: x + w / 2 - (sx - lw / 2) / s, cy: y + h / 2 - (sy - lh / 2) / s };
	}
	let cam = $state(untrack(() => cadrer(cible, W, H)));
	let anim = 0;
	let anime = false;
	let cadree = null;
	let touche = false;
	function viser(b, animer) {
		cancelAnimationFrame(anim);
		anime = false;
		const reduit = typeof matchMedia !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
		if (!animer || reduit) {
			cam = cadrer(b, W, H);
			return;
		}
		const debut = { ...cam };
		const t0 = performance.now();
		anime = true;
		const pas = (now) => {
			const k = Math.min(1, (now - t0) / 650);
			const e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
			const fin = cadrer(b, W, H);
			cam = { s: debut.s * Math.pow(fin.s / debut.s, e), cx: debut.cx + (fin.cx - debut.cx) * e, cy: debut.cy + (fin.cy - debut.cy) * e };
			if (k < 1) anim = requestAnimationFrame(pas);
			else anime = false;
		};
		anim = requestAnimationFrame(pas);
	}
	$effect(() => {
		const code = t.code;
		const b = cible;
		W;
		H;
		untrack(() => {
			if (cadree !== code) {
				const depuis = cadree === null ? memoire.camera : cam;
				if (depuis) cam = { ...depuis };
				viser(b, !!depuis);
				cadree = code;
				touche = false;
			} else if (!touche && !anime) viser(b, false);
		});
	});
	onDestroy(() => {
		if (typeof cancelAnimationFrame === 'undefined') return;
		cancelAnimationFrame(anim);
		memoire.camera = { ...cam };
	});
	const vb = $derived({ x: cam.cx - W / 2 / cam.s, y: cam.cy - H / 2 / cam.s, l: W / cam.s, h: H / cam.s });
	const P = (x, y) => [(x - vb.x) * cam.s, (y - vb.y) * cam.s];

	function zoomer(f, mx = W / 2, my = H / 2) {
		cancelAnimationFrame(anim);
		anime = false;
		touche = true;
		const largeur = fond?.largeur ?? d?.carte?.largeur ?? 1000;
		const s = Math.min(Math.max(cam.s * f, W / (largeur * 1.6)), 60);
		const X = cam.cx + (mx - W / 2) / cam.s;
		const Y = cam.cy + (my - H / 2) / cam.s;
		cam = { s, cx: X - (mx - W / 2) / s, cy: Y - (my - H / 2) / s };
	}
	function recadrer() {
		touche = false;
		viser(cible, true);
	}
	// La molette zoome sans Ctrl (demande de T du 16 novembre), autour du pointeur.
	$effect(() => {
		const el = carteEl?.querySelector('svg.tq-svg');
		if (!el) return;
		const roue = (ev) => {
			ev.preventDefault();
			const r = el.getBoundingClientRect();
			const dd = ev.deltaY * (ev.deltaMode === 1 ? 33 : ev.deltaMode === 2 ? 400 : 1);
			zoomer(Math.exp(-Math.max(-240, Math.min(240, dd)) * 0.0022), ev.clientX - r.left, ev.clientY - r.top);
		};
		el.addEventListener('wheel', roue, { passive: false });
		return () => el.removeEventListener('wheel', roue);
	});
	let glisse = $state(null);
	let aGlisse = false;
	function appui(ev) {
		if (ev.button !== 0 || ev.target.closest?.('[data-id]')) return;
		glisse = { x: ev.clientX, y: ev.clientY, cx: cam.cx, cy: cam.cy };
		aGlisse = false;
	}
	function deplacement(ev) {
		if (!glisse) return;
		const dx = ev.clientX - glisse.x;
		const dy = ev.clientY - glisse.y;
		if (!aGlisse && Math.hypot(dx, dy) < 4) return;
		if (!aGlisse) {
			aGlisse = true;
			touche = true;
			cancelAnimationFrame(anim);
			anime = false;
			ev.currentTarget.setPointerCapture?.(ev.pointerId);
		}
		cam = { s: cam.s, cx: glisse.cx - dx / cam.s, cy: glisse.cy - dy / cam.s };
	}
	function relache() {
		glisse = null;
	}

	// ------------------------------------------------------------------------------------------- fond
	const communesFond = $derived(fond?.communes ?? d?.carte?.voisinage ?? []);
	const parCode = $derived(new Map(communesFond.map((c) => [c.c, c])));
	const epciCourant = $derived(t.type === 'epci' ? t.code : t.type === 'commune' ? (donnees?.territoire?.epci?.code ?? parCode.get(t.code)?.e ?? null) : null);
	const membre = (c) => (t.type === 'commune' ? c.c === t.code : t.type === 'epci' ? c.e === t.code : true);
	const slugEpci = $derived(new Map((fond?.intercommunalites ?? []).map((e) => [e.c, e])));
	const centresEpci = $derived.by(() => {
		const m = new Map();
		for (const c of fond?.communes ?? []) {
			if (!c.e) continue;
			const x = m.get(c.e) ?? { x: 0, y: 0, n: 0 };
			x.x += c.x;
			x.y += c.y;
			x.n += 1;
			m.set(c.e, x);
		}
		return m;
	});
	// Le zoom fait passer d'un niveau à l'autre (demande de T du 15 novembre) : vue large, un clic ouvre
	// l'intercommunalité ; vue rapprochée, la commune. Même seuil que la carte des indicateurs.
	const SEUIL_COMMUNES = 100;
	const niveauClic = $derived(((fond?.metres_par_unite ?? 70) / cam.s) < SEUIL_COMMUNES ? 'commune' : 'epci');
	function cibleCommune(code) {
		const c = parCode.get(code);
		if (!c) return null;
		if (niveauClic === 'epci') {
			const e = c.e && slugEpci.get(c.e);
			return e && !(t.type === 'epci' && e.c === t.code) ? { href: lienTerritoire('epci', e.s), texte: `Cliquer : la carte de ${e.n}, même planche.` } : null;
		}
		return c.c !== t.code ? { href: lienTerritoire('commune', c.s), texte: 'Cliquer : la carte de la commune, même planche.' } : null;
	}
	function ouvrirCommune(code) {
		const x = cibleCommune(code);
		if (x?.href) goto(x.href, { reset: false });
	}
	// Commune d'un siège placé à son adresse : le point est cherché dans le contour des communes les plus proches (règle
	// pair-impair sur les anneaux du chemin). Hors du département, pas de nom : la distance seule.
	const anneauxParCode = new Map();
	function anneaux(code, d) {
		if (!anneauxParCode.has(code)) {
			anneauxParCode.set(
				code,
				d
					.split('M')
					.slice(1)
					.map((m) => {
						const n = m.match(/-?\d+(?:\.\d+)?/g)?.map(Number) ?? [];
						let x = n[0];
						let y = n[1];
						const pts = [[x, y]];
						for (let i = 2; i + 1 < n.length; i += 2) {
							x += n[i];
							y += n[i + 1];
							pts.push([x, y]);
						}
						return pts;
					})
			);
		}
		return anneauxParCode.get(code);
	}
	function dansCommune(x, y, c) {
		let dedans = false;
		for (const pts of anneaux(c.c, c.d)) {
			for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
				const [xi, yi] = pts[i];
				const [xj, yj] = pts[j];
				if (yi > y !== yj > y && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) dedans = !dedans;
			}
		}
		return dedans;
	}
	const villes = new Map();
	function villeDe(a) {
		const c = a.siege?.commune && parCode.get(a.siege.commune);
		if (c) return c.n;
		if (!fond) return null;
		const cle = `${a.siege.x},${a.siege.y}`;
		if (!villes.has(cle)) {
			const proches = [...fond.communes].sort((p, q) => Math.hypot(p.x - a.siege.x, p.y - a.siege.y) - Math.hypot(q.x - a.siege.x, q.y - a.siege.y)).slice(0, 15);
			villes.set(cle, proches.find((p) => dansCommune(a.siege.x, a.siege.y, p))?.n ?? null);
		}
		return villes.get(cle);
	}

	// ------------------------------------------------------------------------------------------- placement
	// Les pièces sont groupées par siège ; plusieurs au même endroit s'ouvrent en éventail, reliées au point du siège.
	// Hors du cadre, elles se rangent au bord, du côté de leur siège, avec la ville et la distance. Un nom ne s'affiche
	// que s'il ne recouvre ni une pièce, ni un lieu, ni un nom déjà posé.
	const placement = $derived.by(() => {
		const vide = { emblemes: [], attaches: [], points: [], bords: [], lieux: [], noms: [], sans: [], etiquettes: [] };
		if (!pl || !W || !H) return vide;
		const x0 = ZONE.g;
		const x1 = W - ZONE.d;
		const y0 = ZONE.h;
		const y1 = H - ZONE.b;
		const ids = actifs.acteurs ? Object.keys(pieces).filter((id) => acteurs[id]) : [];
		const groupes = new Map();
		const sans = [];
		for (const id of ids) {
			const a = acteurs[id];
			if (!a.siege) {
				sans.push(id);
				continue;
			}
			const cle = `${a.siege.x},${a.siege.y}`;
			if (!groupes.has(cle)) groupes.set(cle, []);
			groupes.get(cle).push(id);
		}
		const pos = {};
		const ancres = {};
		const etiq = {};
		const attaches = [];
		const points = [];
		const dehors = [];
		const rang = (id) => (COLLECTIVITES.includes(acteurs[id].famille) ? 0 : SECONDAIRES.includes(acteurs[id].famille) ? 2 : 1);
		for (const [cle, liste] of groupes) {
			const [gx, gy] = cle.split(',').map(Number);
			const [px, py] = P(gx, gy);
			if (!(px > x0 && px < x1 && py > y0 && py < y1)) {
				const proche = dehors.find((g) => Math.hypot(g.px - px, g.py - py) < 90);
				if (proche) proche.liste.push(...liste);
				else dehors.push({ liste: [...liste], px, py, gx, gy });
				continue;
			}
			liste.sort((a, b) => rang(a) - rang(b) || a.localeCompare(b));
			const n = liste.length;
			const rayon = 28 + n * 5;
			liste.forEach((id, i) => {
				let x = px;
				let y = py;
				let ang = Math.PI / 2;
				if (n > 1) {
					ang = -Math.PI / 2 + (i * 2 * Math.PI) / n;
					x = px + rayon * Math.cos(ang);
					y = py + rayon * Math.sin(ang);
				}
				pos[id] = [x, y];
				ancres[id] = [px, py];
				etiq[id] = { ang, nom: rang(id) === 0 || n <= 3 || t.type === 'commune' };
			});
			if (n > 1) points.push([px, py]);
		}
		// Deux sièges voisins : les pièces s'écartent l'une de l'autre, un trait les relie à leur siège.
		const dedans = Object.keys(pos);
		for (let iter = 0; iter < 40; iter++) {
			let bouge = false;
			for (let i = 0; i < dedans.length; i++) {
				for (let j = i + 1; j < dedans.length; j++) {
					const p = pos[dedans[i]];
					const q = pos[dedans[j]];
					const dx = q[0] - p[0];
					const dy = q[1] - p[1];
					const dd = Math.hypot(dx, dy) || 0.01;
					if (dd < 34) {
						const k = (34 - dd) / 2 / dd;
						p[0] -= dx * k;
						p[1] -= dy * k;
						q[0] += dx * k;
						q[1] += dy * k;
						bouge = true;
					}
				}
			}
			if (!bouge) break;
		}
		for (const id of dedans) {
			const [ax, ay] = ancres[id];
			const [x, y] = pos[id];
			if (Math.hypot(x - ax, y - ay) > 8) attaches.push([ax, ay, x, y]);
		}
		// Hors du cadre : au bord, du côté du siège.
		const cx = (x0 + x1) / 2;
		const cy = (y0 + y1) / 2;
		const centre = [vb.x + cx / cam.s, vb.y + cy / cam.s];
		const places = [];
		const bords = [];
		const boitesBords = [];
		const rangees = [];
		dehors.sort((a, b) => Math.atan2(a.py - cy, a.px - cx) - Math.atan2(b.py - cy, b.px - cx));
		for (const g of dehors) {
			g.liste.sort((a, b) => rang(a) - rang(b) || a.localeCompare(b));
			const dx = g.px - cx;
			const dy = g.py - cy;
			const k = Math.min(Math.abs((dx > 0 ? x1 - cx : x0 - cx) / (dx || 1e-9)), Math.abs((dy > 0 ? y1 - 20 - cy : y0 + 20 - cy) / (dy || 1e-9)));
			let bx = cx + dx * k;
			let by = cy + dy * k;
			const horiz = Math.abs(dx / (x1 - cx)) > Math.abs(dy / (y1 - cy));
			const n = g.liste.length;
			const rangee = () =>
				g.liste.map((_, i) => {
					const o = (i - (n - 1) / 2) * 34;
					return horiz ? [bx - Math.sign(dx) * 14, by + o] : [bx + o, by - Math.sign(dy) * 14];
				});
			const caler = () => {
				const r = rangee();
				const xs = r.map((q) => q[0]);
				const ys = r.map((q) => q[1]);
				if (Math.max(...xs) > x1) bx -= Math.max(...xs) - x1;
				if (Math.min(...xs) < x0) bx += x0 - Math.min(...xs);
				if (Math.max(...ys) > y1) by -= Math.max(...ys) - y1;
				if (Math.min(...ys) < y0) by += y0 - Math.min(...ys);
			};
			caler();
			let r = rangee();
			for (let essai = 0; essai < 12 && r.some(([x, y]) => places.some(([u, v]) => Math.hypot(x - u, y - v) < 34)); essai++) {
				if (horiz) by -= 36 * Math.sign(dy || 1);
				else bx -= 36 * Math.sign(dx || 1);
				caler();
				r = rangee();
			}
			places.push(...r);
			g.liste.forEach((id, i) => {
				pos[id] = r[i];
				etiq[id] = { ang: 0, nom: false };
			});
			rangees.push({ g, r, horiz, dx, dy, n });
		}
		// Étiquettes des bords, une fois toutes les rangées posées : la ville et la distance, sans recouvrir une pièce
		// ni une autre étiquette ; à défaut de place, la flèche seule.
		for (const { g, r, horiz, dx, dy, n } of rangees) {
			const km = Math.round((Math.hypot(g.gx - centre[0], g.gy - centre[1]) * (fond?.metres_par_unite ?? 0)) / 1000);
			const ville = villeDe(acteurs[g.liste[0]]);
			const mx = (r[0][0] + r[n - 1][0]) / 2;
			const my = (r[0][1] + r[n - 1][1]) / 2;
			const texte = [ville, km ? `${km} km` : null].filter(Boolean).join(' · ');
			const anc = horiz ? (dx > 0 ? 'end' : 'start') : 'middle';
			const larg = texte.length * 6.2;
			const lx = horiz ? mx - Math.sign(dx) * 22 : mx;
			const ly = horiz ? my + 4 : my - Math.sign(dy) * 26 + 4;
			const boiteTexte = (x, y) => {
				const xg = anc === 'start' ? x : anc === 'end' ? x - larg : x - larg / 2;
				return [xg - 2, y - 11, xg + larg + 2, y + 3];
			};
			const recouvre = (b) => b[0] < 2 || b[2] > W - 2 || [...boitesBords, ...places.map(([u, v]) => [u - 16, v - 16, u + 16, v + 16])].some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
			const essais = horiz
				? [[0, 0], [0, -17 * n - 8], [0, 17 * n + 8]]
				: [[0, 0], [-(larg / 2 + 17 * n + 6), 26 * Math.sign(dy)], [larg / 2 + 17 * n + 6, 26 * Math.sign(dy)], [0, -18 * Math.sign(dy)]];
			let place = null;
			for (const [ox, oy] of essais) {
				const b = boiteTexte(lx + ox, ly + oy);
				if (!recouvre(b)) {
					place = [lx + ox, ly + oy, b];
					break;
				}
			}
			if (place) boitesBords.push(place[2]);
			bords.push({
				cle: g.liste.join('|'),
				fx: horiz ? mx + Math.sign(dx) * 22 : mx,
				fy: horiz ? my : my + Math.sign(dy) * 22,
				ang: (Math.atan2(dy, dx) * 180) / Math.PI,
				x: place ? place[0] : lx,
				y: place ? place[1] : ly,
				anc,
				texte: place ? texte : ''
			});
		}
		// Lieux : posés dans la vue seulement ; un lieu se montre quand l'un de ses éléments est dans un registre ouvert.
		const lieuxPoses = [];
		for (const l of pl.lieux ?? []) {
			if (!(l.liens ?? []).some((e) => actif(elements.get(e)?.registre))) continue;
			const [x, y] = P(l.x, l.y);
			if (x < -20 || x > W + 20 || y < -20 || y > H + 20) continue;
			lieuxPoses.push({ l, x, y });
		}
		// Noms des pièces.
		const boites = Object.entries(pos).map(([id, p]) => ({ id, b: [p[0] - 15, p[1] - 15, p[0] + 15, p[1] + 15] }));
		for (const o of lieuxPoses) if (o.l.type !== 'arret') boites.push({ id: o.l.id, b: [o.x - 8, o.y - 8, o.x + 8, o.y + 8] });
		const posees = [];
		const libre = (id, b) =>
			b[0] > 2 &&
			b[2] < W - 2 &&
			!boites.some((o) => o.id !== id && b[0] < o.b[2] && b[2] > o.b[0] && b[1] < o.b[3] && b[3] > o.b[1]) &&
			!posees.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1]);
		const noms = {};
		for (const id of Object.keys(pos).sort((a, b) => (a === sel ? -1 : b === sel ? 1 : rang(a) - rang(b)))) {
			const e = etiq[id];
			if (!e?.nom && id !== sel) continue;
			const p = pos[id];
			const texte = nomCourt(acteurs[id]);
			const larg = texte.length * 5.7;
			const a0 = p[0] > W - 170 ? Math.PI : (e?.ang ?? Math.PI / 2);
			let place = null;
			for (const ang of [a0, a0 + Math.PI, Math.PI, 0, Math.PI / 2, -Math.PI / 2]) {
				const c = Math.cos(ang);
				const s = Math.sin(ang);
				const anc = c > 0.35 ? 'start' : c < -0.35 ? 'end' : 'middle';
				const x = c * 22;
				const y = Math.abs(c) > 0.35 ? s * 10 + 4 : s > 0 ? 30 : -22;
				const xg = p[0] + (anc === 'start' ? x : anc === 'end' ? x - larg : x - larg / 2);
				const b = [xg - 2, p[1] + y - 10, xg + larg + 2, p[1] + y + 3];
				if (libre(id, b)) {
					place = { anc, x, y, b };
					break;
				}
			}
			if (!place && id !== sel) continue;
			place ??= { anc: 'middle', x: 0, y: 30, b: [0, 0, 0, 0] };
			posees.push(place.b);
			noms[id] = { texte, ...place };
		}
		// Noms de lieux du fond : les intercommunalités au département, les communes ailleurs, s'ils ont la place.
		const etiquettes = [];
		const prises = [...boites.map((o) => o.b), ...posees, ...boitesBords];
		const poser = (cle, x, y, texte, cls) => {
			if (!(x > 0 && x < W && y > ZONE.h - 20 && y < H)) return;
			const demi = texte.length * 2.9;
			for (const dy of [4, 18, -12]) {
				const b = [x - demi, y + dy - 10, x + demi, y + dy + 3];
				if (prises.some((o) => b[0] < o[2] && b[2] > o[0] && b[1] < o[3] && b[3] > o[1])) continue;
				prises.push(b);
				etiquettes.push({ cle, x, y: y + dy, texte, cls });
				return;
			}
		};
		if (fond && t.type === 'departement') {
			for (const e of fond.intercommunalites ?? []) {
				const c = centresEpci.get(e.c);
				if (c) poser(e.c, ...P(c.x / c.n, c.y / c.n), e.n.replace(/^Communauté (de communes|d'agglomération)( du| de la| des| de l'| de)?\s*/i, 'CC ').replace(/^CC $/, e.n), 'faible');
			}
		} else if (fond) {
			for (const c of fond.communes) {
				if (c.c === t.code) continue;
				if (t.type === 'epci' && c.e !== t.code) continue;
				poser(c.c, ...P(c.x, c.y), c.n, t.type === 'epci' ? 'faible' : 'voisine');
			}
		}
		const emblemes = Object.entries(pos).map(([id, [x, y]]) => ({ id, x, y, nom: noms[id] ?? null }));
		return { emblemes, attaches, points, bords, lieux: lieuxPoses, noms, sans, etiquettes };
	});
	const posActeur = $derived(new Map(placement.emblemes.map((e) => [e.id, e])));
	// Fils : les liens de l'acteur désigné avec les autres pièces (appartenance déclarée, contrôle prévu par la loi).
	const fils = $derived.by(() => {
		if (!foyer || !acteurs[foyer] || !pl) return [];
		return (pl.liens ?? [])
			.filter((l) => (l.de === foyer || l.vers === foyer) && posActeur.has(l.de) && posActeur.has(l.vers))
			.map((l, i) => {
				const a = posActeur.get(l.de);
				const b = posActeur.get(l.vers);
				const dx = b.x - a.x;
				const dy = b.y - a.y;
				const len = Math.hypot(dx, dy) || 1;
				const courbe = Math.min(60, len * 0.22);
				const qx = (a.x + b.x) / 2 - (dy / len) * courbe;
				const qy = (a.y + b.y) / 2 + (dx / len) * courbe;
				const k = 0.6;
				const lx = (1 - k) ** 2 * a.x + 2 * (1 - k) * k * qx + k * k * b.x;
				const ly = (1 - k) ** 2 * a.y + 2 * (1 - k) * k * qy + k * k * b.y;
				return { cle: `${l.de}>${l.vers}>${i}`, l, d: `M${a.x},${a.y}Q${qx},${qy} ${b.x},${b.y}`, lx, ly, w: l.texte.length * 5.3 + 14 };
			});
	});

	// ------------------------------------------------------------------------------------------- registres
	const compte = (reg) => {
		if (!pl) return { n: 0, manque: 0 };
		const l = pl.elements.filter((e) => e.registre === reg);
		const manque = l.filter((e) => e.a_charger).length;
		if (reg === 'acteurs') return { n: Object.keys(pieces).filter((id) => acteurs[id]).length, manque };
		if (reg === 'calendrier') return { n: pl.calendrier.length, manque };
		return { n: l.length - manque, manque };
	};
	const rencontres = $derived((pl?.elements ?? []).filter((e) => e.registre === 'rapprochements'));
	const groupesRoles = $derived(
		ORDRE_ROLES.map((r) => [r, Object.keys(pieces).filter((id) => acteurs[id] && pieces[id].roles.includes(r)).sort((a, b) => acteurs[a].nom.localeCompare(acteurs[b].nom, 'fr'))]).filter(([, l]) => l.length)
	);
	const famillesPresentes = $derived([...new Set(Object.keys(pieces).map((id) => acteurs[id]?.famille).filter(Boolean))]);
	const typesPresents = $derived([...new Set((pl?.lieux ?? []).map((l) => l.type))]);

	// ------------------------------------------------------------------------------------------- réseau
	const reseau = $derived.by(() => {
		const ids = Object.keys(pieces)
			.filter((id) => acteurs[id] && rolesDe(id).length)
			.sort((a, b) => ORDRE_ROLES.indexOf(rolePrincipal(a)) - ORDRE_ROLES.indexOf(rolePrincipal(b)) || acteurs[a].nom.localeCompare(acteurs[b].nom, 'fr'));
		const pasY = 23;
		const haut = Math.max(ids.length * pasY + 20, 5 * 56 + 20);
		const xr = 76;
		const xa = 180;
		const ya = (i) => 18 + i * pasY + (haut - 20 - ids.length * pasY) / 2;
		const yr = (j) => 18 + j * ((haut - 36) / 4);
		const noeuds = ids.map((id, i) => ({ id, y: ya(i) }));
		const aretes = noeuds.flatMap(({ id, y }) =>
			rolesDe(id).map((r) => {
				const y0 = yr(ORDRE_ROLES.indexOf(r));
				const x0 = xr + 10;
				return { id, r, principal: r === rolePrincipal(id), d: `M${x0},${y0}C${x0 + 50},${y0} ${xa - 60},${y} ${xa - 13},${y}` };
			})
		);
		const roles = ORDRE_ROLES.map((r, j) => ({ r, y: yr(j), n: ids.filter((id) => rolesDe(id).includes(r)).length }));
		return { haut, xr, xa, noeuds, aretes, roles };
	});
	let survolRole = $state(null);

	// ------------------------------------------------------------------------------------------- calendrier
	let largeurFrise = $state(800);
	const HAUT_FRISE = 112;
	const COULOIRS = [
		['projets', 'Projets'],
		['moyens', 'Moyens'],
		['acteurs', 'Mandats'],
		['calendrier', 'Échéances']
	];
	const aujourdhui = new Date();
	const isoAujourdhui = `${aujourdhui.getFullYear()}-${String(aujourdhui.getMonth() + 1).padStart(2, '0')}-${String(aujourdhui.getDate()).padStart(2, '0')}`;
	const frise = $derived.by(() => {
		const evs = pl?.calendrier ?? [];
		if (!evs.length) return null;
		const annees = evs.map((e) => +e.date.slice(0, 4));
		const a0 = Math.min(...annees);
		const a1 = Math.max(Math.max(...annees), aujourdhui.getFullYear() + 1) + 1;
		const g = 84;
		const dr = 12;
		const L = largeurFrise;
		const X = (iso) => {
			const [a, m, j] = iso.split('-').map(Number);
			return g + ((a - a0 + (m - 1) / 12 + (j - 1) / 365) / (a1 - a0)) * (L - g - dr);
		};
		const Y = (i) => 12 + i * ((HAUT_FRISE - 30) / (COULOIRS.length - 1));
		const pas = Math.max(1, Math.ceil((a1 - a0) / Math.max(1, (L - g) / 46)));
		const graduations = [];
		for (let a = a0; a <= a1; a += pas) graduations.push({ a, x: X(`${a}-01-01`) });
		const points = evs
			.map((e, k) => {
				const i = Math.max(0, COULOIRS.findIndex(([id]) => id === e.registre));
				const visible = actifs.calendrier && actif(e.registre);
				if (e.precision === 'annee') {
					const a = e.date.slice(0, 4);
					return { k, e, i, visible, barre: true, x: X(`${a}-01-01`), w: Math.max(3, X(`${a}-12-31`) - X(`${a}-01-01`)), y: Y(i) };
				}
				return { k, e, i, visible, barre: false, x: X(e.date), y: Y(i) };
			})
			.filter((p) => p.visible);
		return { L, X, Y, graduations, points, xa: X(isoAujourdhui), droite: L - dr };
	});
	const evRelie = (e) => !foyer || (e.liens ?? []).some((x) => relies.has(x)) || (e.liens ?? []).includes(foyer);
	const evenementsDe = (id) => (pl?.calendrier ?? []).filter((e) => (e.liens ?? []).includes(id));

	// ------------------------------------------------------------------------------------------- clavier
	function clavier(ev) {
		if (ev.target.closest?.('input, textarea, select')) return;
		if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.closest?.('[data-id][role=button]')) {
			ev.preventDefault();
			choisir(ev.target.closest('[data-id]').dataset.id);
			return;
		}
		if (ev.key === 'Escape') {
			sel = null;
			survol = null;
			return;
		}
		const n = Number(ev.key);
		if (n >= 1 && n <= registres.length && !ev.ctrlKey && !ev.metaKey && !ev.altKey) {
			const r = registres[n - 1].id;
			actifs[r] = !actifs[r];
		}
	}
	function clic(ev) {
		if (aGlisse) {
			aGlisse = false;
			return;
		}
		const objet = ev.target.closest?.('[data-id]');
		if (objet) {
			choisir(objet.dataset.id);
			return;
		}
		const commune = ev.target.closest?.('[data-c]');
		if (commune) {
			ouvrirCommune(commune.dataset.c);
			return;
		}
		sel = null;
	}
	function survolCarte(ev) {
		const objet = ev.target.closest?.('[data-id]');
		survol = objet ? objet.dataset.id : null;
		const commune = !objet && ev.target.closest?.('[data-c]');
		survolCommune = commune ? commune.dataset.c : null;
	}
	function sortieCarte() {
		survol = null;
		survolCommune = null;
	}

	const hexagone = (r) =>
		Array.from({ length: 6 }, (_, i) => {
			const a = Math.PI / 6 + (i * Math.PI) / 3;
			return `${(r * Math.cos(a)).toFixed(1)},${(r * Math.sin(a)).toFixed(1)}`;
		}).join(' ');
	const tailleCourt = (court) => (court.length > 4 ? 7 : court.length > 3 ? 7.6 : 8.6);
	const titrePlanche = (pid) => donnees?.planches?.[pid]?.titre ?? pid;
	const filAriane = $derived((t.fil ?? []).filter((e) => ['departement', 'epci', 'commune'].includes(e.niveau)));
</script>

{#snippet embleme(id, r)}
	{@const a = acteurs[id]}
	{@const role = rolePrincipal(id)}
	{@const autres = rolesDe(id).filter((x) => x !== role)}
	<g class="tq-emb__corps" style="--c: {role ? `var(--r-${role})` : 'var(--encre-3)'}">
		{#if a.famille === 'etat'}
			<polygon class="tq-forme" points={hexagone(r * 1.08)} />
		{:else if a.famille === 'region'}
			<circle class="tq-forme" {r} /><circle class="tq-anneau" r={r + 4} />
		{:else if a.famille === 'departement'}
			<circle class="tq-forme" {r} />
		{:else if a.famille === 'epci'}
			<circle class="tq-forme" {r} /><circle class="tq-anneau" r={r + 4} stroke-dasharray="2.5 2.5" />
		{:else if a.famille === 'commune'}
			<circle class="tq-forme" r={r * 0.9} />
		{:else if a.famille === 'syndicat'}
			<rect class="tq-forme" x={-r} y={-r} width={2 * r} height={2 * r} rx={r * 0.38} />
		{:else if a.famille === 'consulaire'}
			<rect class="tq-forme" x={-r * 0.8} y={-r * 0.8} width={1.6 * r} height={1.6 * r} rx="2" transform="rotate(45)" />
		{:else if a.famille === 'service'}
			<rect class="tq-forme" x={-r * 0.85} y={-r * 0.85} width={1.7 * r} height={1.7 * r} rx={r * 0.2} />
		{:else if a.famille === 'entreprise'}
			<rect class="tq-forme" x={-r * 0.78} y={-r * 0.78} width={1.56 * r} height={1.56 * r} rx="1.5" />
		{:else}
			<circle class="tq-forme" r={r * 0.82} stroke-dasharray="3 2" />
		{/if}
		{#each autres as x, i (x)}
			{@const ang = Math.PI / 2 + (i - (autres.length - 1) / 2) * 0.55}
			<circle r="2.6" cx={((r + 3) * Math.cos(ang)).toFixed(1)} cy={((r + 3) * Math.sin(ang)).toFixed(1)} style="fill: var(--r-{x})" />
		{/each}
		<text class="tq-emb__court" style="font-size: {tailleCourt(a.court) * (r / 15)}px">{a.court}</text>
	</g>
{/snippet}

{#snippet mini(id, taille = 20)}
	<svg class="tq-mini" width={taille} height={taille} viewBox="-20 -20 40 40" aria-hidden="true">{@render embleme(id, 14)}</svg>
{/snippet}

{#snippet glyphe(type, approche)}
	{#if type === 'gare'}
		<rect class="tq-lieu__fond" x="-8" y="-8" width="16" height="16" rx="4" /><path class="tq-lieu__trait" d="M-3.2-4.5v9M3.2-4.5v9M-4.5-1.8h9M-4.5 1.6h9" />
	{:else if type === 'arret'}
		<circle class="tq-lieu__point" r="3.4" />
	{:else if type === 'etablissement'}
		<rect class="tq-lieu__fond" x="-6.5" y="-6.5" width="13" height="13" rx="2" /><path class="tq-lieu__trait" d="M-4 3.5V-.5l2.6-1.6V0l2.6-1.6V0L3.8-1.6v5.1z" />
	{:else if type === 'friche'}
		<rect class="tq-lieu__fond tq-lieu__fond--friche" x="-7" y="-7" width="14" height="14" rx="2" class:tq-approche={approche} />
	{:else if type === 'risque'}
		<path class="tq-lieu__fond tq-lieu__fond--risque" d="M0-8.5 8.5 7h-17z" class:tq-approche={approche} /><path class="tq-lieu__trait tq-lieu__trait--risque" d="M0-2.8v4.4M0 3.6v.5" />
	{:else}
		<circle class="tq-lieu__fond" r="5" />
	{/if}
{/snippet}

{#snippet source(src, periode)}
	{#if src}
		<span class="tq-src"
			>Source :
			{#each listeSources(src) as s, i (s)}{#if i}{' · '}{/if}{#if s === 'droit'}<a href="https://www.legifrance.gouv.fr/" target="_blank" rel="noopener">la loi (Légifrance)</a>{:else if sources[s]}<a href={lienSource(s)} title={sources[s].nom}>{sources[s].producteur.split(',')[0]}</a>{:else}{s}{/if}{/each}{#if periode}{' · '}{periode}{/if}</span
		>
	{/if}
{/snippet}

{#snippet ligne(e)}
	<!-- svelte-ignore a11y_no_static_element_interactions -->
	<div
		class="tq-ligne"
		class:tq-ligne--manque={e.a_charger}
		class:tq-ligne--reliee={foyer && relies.has(e.id) && foyer !== e.id}
		class:tq-ligne--choisie={sel === e.id}
		onpointerenter={() => (survol = e.id)}
		onpointerleave={() => (survol = null)}
	>
		{#if e.a_charger}
			{e.texte}<span class="tq-src">À charger · {e.a_charger}</span>
		{:else}
			{#if e.politique && e.nature !== 'resume' && donnees?.politiques?.[e.politique]}<span class="tq-politique">{donnees.politiques[e.politique]}</span>{/if}
			<button type="button" class="tq-ligne__texte" onclick={() => choisir(e.id)}>{e.texte}</button>
			{#if e.competences?.length}<span class="tq-src">Compétence{e.competences.length > 1 ? 's' : ''} : {e.competences.join(' ; ')}</span>{/if}
			{#if e.fondement}<span class="tq-src">{#if e.lien}<a href={e.lien} target="_blank" rel="noopener">{e.fondement}</a>{:else}{e.fondement}{/if}</span>{/if}
			{@render source(e.source, e.periode)}
			{#if e.liste?.length}
				<details>
					<summary>{e.liste.length} élément{e.liste.length > 1 ? 's' : ''}</summary>
					<ul>
						{#each e.liste as x, i (i)}
							<li>{#if x.lien}<a href={x.lien} target="_blank" rel="noopener">{x.nom}</a>{:else}{x.nom}{/if}{#if x.detail}<small> · {x.detail}</small>{/if}</li>
						{/each}
					</ul>
				</details>
			{/if}
			{#if e.note}
				<details><summary>Méthode</summary><span class="tq-src">{e.note}</span></details>
			{/if}
		{/if}
	</div>
{/snippet}

{#snippet chip(id)}
	<button
		type="button"
		class="tq-chip"
		class:tq-chip--eteint={foyer && !relies.has(id)}
		onclick={() => choisir(id)}
		onpointerenter={() => (survol = id)}
		onpointerleave={() => (survol = null)}>{@render mini(id)}<span>{nomCourt(acteurs[id])}</span></button
	>
{/snippet}

<!-- svelte-ignore a11y_no_noninteractive_element_interactions -->
<section class="tq" aria-label="Carte tactique de {t.nom}" onkeydown={clavier}>
	<header class="tq__cadre">
		<div class="tq__reglage">
			<span class="tq__etiquette" id="tq-et-planche">Problématique</span>
			<div class="tq__planches" role="radiogroup" aria-labelledby="tq-et-planche">
				{#each Object.keys(donnees?.planches ?? { economie: 1, mobilite: 1 }) as pid (pid)}
					<button type="button" role="radio" aria-checked={planche === pid} onclick={() => ((planche = pid), (sel = null))}
						>{donnees ? titrePlanche(pid) : pid === 'economie' ? 'Accueillir une activité économique' : 'Mobilité et desserte'}</button
					>
				{/each}
			</div>
		</div>
		<div class="tq__reglage">
			<span class="tq__etiquette">Échelle</span>
			<nav class="tq__echelles" aria-label="Échelle">
				{#each filAriane as e, i (e.niveau)}
					{#if i}<span aria-hidden="true">›</span>{/if}
					{#if e.niveau === t.type || !e.slug}
						<span class="tq__echelle" aria-current={e.niveau === t.type ? 'page' : undefined}>{e.nom}</span>
					{:else}
						<a class="tq__echelle" href={lienTerritoire(e.niveau, e.slug)} data-sveltekit-reset="false">{e.nom}</a>
					{/if}
				{/each}
				{#if t.type === 'departement'}<span class="tq__indice">› choisir une intercommunalité sur la carte</span>{:else if t.type === 'epci'}<span class="tq__indice">› choisir une commune</span>{/if}
			</nav>
		</div>
	</header>

	<aside class="tq__registres" aria-label="Registres">
		<div class="tq__titre-col"><span>Registres</span><span>touches 1 à 6</span></div>
		{#each registres as r, i (r.id)}
			{@const c = compte(r.id)}
			<button type="button" class="tq-registre" aria-pressed={actifs[r.id]} title="{r.besoin} (touche {i + 1})" onclick={() => (actifs[r.id] = !actifs[r.id])}>
				<span class="tq-registre__ico"><svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">{@html ICONES[r.id]}</svg></span>
				<span class="tq-registre__texte"
					><b>{r.nom}<span class="tq-registre__compte">{c.n}</span></b><small>{r.question}{#if c.manque}<em> · +{c.manque} à charger</em>{/if}</small></span
				>
				<span class="tq-interrupteur" aria-hidden="true"></span>
			</button>
		{:else}
			<p class="tq__attente">{echec ? 'Planche indisponible pour ce territoire.' : 'Chargement des registres…'}</p>
		{/each}
		{#if placement.sans.length}
			<div class="tq__sans">
				<h3>Sans position connue</h3>
				<div class="tq-chips">{#each placement.sans as id (id)}{@render chip(id)}{/each}</div>
			</div>
		{/if}
		{#if pl}
			<div class="tq__legende">
				<h3>La forme dit la famille</h3>
				<ul>
					{#each Object.keys(FAMILLES).filter((f) => famillesPresentes.includes(f)) as f (f)}
						<li>
							<svg width="20" height="20" viewBox="-20 -20 40 40" aria-hidden="true">
								{#if f === 'etat'}<polygon class="tq-forme tq-forme--legende" points={hexagone(15)} />
								{:else if f === 'region'}<circle class="tq-forme tq-forme--legende" r="13" /><circle class="tq-anneau tq-forme--legende" r="17" />
								{:else if f === 'epci'}<circle class="tq-forme tq-forme--legende" r="13" /><circle class="tq-anneau tq-forme--legende" r="17" stroke-dasharray="2.5 2.5" />
								{:else if f === 'departement' || f === 'commune'}<circle class="tq-forme tq-forme--legende" r={f === 'commune' ? 12 : 14} />
								{:else if f === 'syndicat'}<rect class="tq-forme tq-forme--legende" x="-14" y="-14" width="28" height="28" rx="5" />
								{:else if f === 'consulaire'}<rect class="tq-forme tq-forme--legende" x="-11" y="-11" width="22" height="22" rx="2" transform="rotate(45)" />
								{:else if f === 'service'}<rect class="tq-forme tq-forme--legende" x="-12" y="-12" width="24" height="24" rx="3" />
								{:else if f === 'entreprise'}<rect class="tq-forme tq-forme--legende" x="-11" y="-11" width="22" height="22" rx="1.5" />
								{:else}<circle class="tq-forme tq-forme--legende" r="12" stroke-dasharray="3 2" />{/if}
							</svg>{FAMILLES[f]}
						</li>
					{/each}
				</ul>
				<h3>L'anneau dit le rôle</h3>
				<ul>
					{#each ORDRE_ROLES as r (r)}
						<li><span class="tq-puce" style="border-color: var(--r-{r})"></span>{nomsRoles[r] ?? ROLES_COURTS[r]}</li>
					{/each}
					<li class="tq-large tq-discret">Un point sur l'anneau : un rôle de plus.</li>
				</ul>
				{#if typesPresents.length}
					<h3>Sur le terrain</h3>
					<ul>
						{#each typesPresents as ty (ty)}
							<li class="tq-large"><svg width="18" height="18" viewBox="-10 -10 20 20" aria-hidden="true">{@render glyphe(ty, ty === 'friche' || ty === 'risque')}</svg>{TYPES_LIEUX[ty] ?? ty}</li>
						{/each}
						{#if typesPresents.includes('friche') || typesPresents.includes('risque')}<li class="tq-large tq-discret">Tireté : posé au centre de la commune, position exacte à charger.</li>{/if}
					</ul>
				{/if}
			</div>
		{/if}
	</aside>

	<div class="tq__carte" bind:this={carteEl} bind:clientWidth={W} bind:clientHeight={H}>
		<!-- svelte-ignore a11y_click_events_have_key_events -->
		<!-- svelte-ignore a11y_no_static_element_interactions -->
		<svg
			class="tq-svg"
			class:tq-svg--glisse={!!glisse}
			viewBox="{vb.x} {vb.y} {vb.l} {vb.h}"
			preserveAspectRatio="xMidYMid meet"
			role="img"
			aria-label="Carte de la planche « {pl?.titre ?? ''} » : {t.nom}"
			onclick={clic}
			onpointerdown={appui}
			onpointermove={deplacement}
			onpointerup={relache}
			onpointercancel={relache}
			onpointerover={survolCarte}
			onpointerleave={sortieCarte}
		>
			<defs>
				<pattern id="tq-hachure" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="4" height="4" fill="var(--surface)" /><line x1="0" y1="0" x2="0" y2="4" stroke="#b07a4a" stroke-width="1.4" /></pattern>
				<marker id="tq-pointe" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="var(--encre-2)" /></marker>
				<filter id="tq-halo" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur in="SourceGraphic" stdDeviation="2.6" result="f" /><feMerge><feMergeNode in="f" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
			</defs>
			<g class="tq-geo" data-echelle={t.type}>
				{#each communesFond as c (c.c)}
					<path
						class="tq-c"
						class:tq-c--membre={membre(c)}
						class:tq-c--famille={epciCourant && c.e === epciCourant}
						class:tq-c--focus={t.type === 'commune' && c.c === t.code}
						class:tq-c--perimetre={perimetre.has(c.c)}
						class:tq-c--survol={survolCommune === c.c}
						d={c.d}
						data-c={c.c}
					/>
				{/each}
				{#if fond}
					{#if t.type === 'departement'}<path class="tq-limites-epci" d={fond.epci} />{/if}
					{#if epciCourant && fond.contours_epci?.[epciCourant]}<path class="tq-contour-epci" d={fond.contours_epci[epciCourant]} />{/if}
					<path class="tq-dep" d={fond.departement} />
				{/if}
			</g>
			<g class="tq-calque" transform="translate({vb.x} {vb.y}) scale({1 / cam.s})">
				{#each placement.etiquettes as e (e.cle)}
					<text class="tq-etiquette tq-etiquette--{e.cls}" x={e.x} y={e.y} text-anchor="middle">{e.texte}</text>
				{/each}
				{#each fils as f (f.cle)}
					<path class="tq-fil tq-fil--{f.l.nature}" d={f.d} marker-end="url(#tq-pointe)" />
					<rect class="tq-fil__pilule" x={f.lx - f.w / 2} y={f.ly - 9} width={f.w} height="18" rx="9" />
					<text class="tq-fil__texte" x={f.lx} y={f.ly + 3.5} text-anchor="middle">{f.l.texte}</text>
				{/each}
				{#each placement.attaches as [ax, ay, x, y], i (i)}
					<path class="tq-attache" d="M{ax},{ay}L{x},{y}" />
				{/each}
				{#each placement.points as [x, y], i (i)}
					<circle class="tq-point-siege" cx={x} cy={y} r="2.6" />
				{/each}
				{#each placement.lieux as o (o.l.id)}
					<g
						class="tq-lieu tq-lieu--{o.l.type}"
						class:tq-attenue={!relie(o.l.id)}
						class:tq-choisi={sel === o.l.id || survol === o.l.id}
						transform="translate({o.x.toFixed(1)},{o.y.toFixed(1)})"
						data-id={o.l.id}
						role="button"
						tabindex="-1"
						aria-label={o.l.nom}
					>
						{@render glyphe(o.l.type, o.l.approche)}
					</g>
				{/each}
				{#each placement.bords as b (b.cle)}
					<path class="tq-bord__fleche" transform="translate({b.fx},{b.fy}) rotate({b.ang})" d="M5 0-4-5v10z" />
					{#if b.texte}<text class="tq-bord__texte" x={b.x} y={b.y} text-anchor={b.anc}>{b.texte}</text>{/if}
				{/each}
				{#each placement.emblemes as e (e.id)}
					<g
						class="tq-emb"
						class:tq-attenue={!relie(e.id)}
						class:tq-choisi={sel === e.id || survol === e.id}
						transform="translate({e.x.toFixed(1)},{e.y.toFixed(1)})"
						data-id={e.id}
						role="button"
						tabindex="0"
						aria-label={acteurs[e.id].nom}
					>
						{@render embleme(e.id, 15)}
						{#if e.nom}<text class="tq-emb__nom" x={e.nom.x.toFixed(1)} y={e.nom.y.toFixed(1)} text-anchor={e.nom.anc}>{e.nom.texte}</text>{/if}
					</g>
				{/each}
			</g>
		</svg>

		<div class="tq__question" aria-live="polite">
			<small>{pl?.titre ?? 'Carte tactique'} · {t.nom}</small>
			<b>{pl?.question ?? ' '}</b>
		</div>

		{#if survol || survolCommune || survolEv}
			<div class="tq__apercu" aria-hidden="true">
				{#if survolEv}
					<div class="tq__surtitre">{dateFr(survolEv.date, survolEv.precision)}</div>
					<b>{survolEv.texte}</b>
					{#if survolEv.detail}<p>{survolEv.detail}</p>{/if}
					<p>{@render source(survolEv.source)}</p>
				{:else if survol && acteurs[survol]}
					{@const a = acteurs[survol]}
					<div class="tq__surtitre">{FAMILLES[a.famille] ?? a.famille}{a.nature && a.nature !== FAMILLES[a.famille] ? ` · ${a.nature}` : ''}</div>
					<b>{a.nom}</b>
					<div class="tq__roles">
						{#each rolesDe(survol) as r (r)}<span class="tq-etiq-role" style="--c: var(--r-{r})">{ROLES_COURTS[r]}</span>{/each}
					</div>
					{#if a.siege}<p>Siège {a.siege.precision === 'adresse' ? 'à son adresse publiée' : 'placé au centre de sa commune : adresse à charger'}.</p>{:else}<p>Position du siège à charger.</p>{/if}
				{:else if survol && lieux.get(survol)}
					{@const l = lieux.get(survol)}
					<div class="tq__surtitre">{TYPES_LIEUX[l.type] ?? l.type}</div>
					<b>{l.nom}</b>
					{#if l.detail}<p>{l.detail}</p>{/if}
					{#if l.approche}<p>Posé au centre de la commune : la position exacte est à charger.</p>{/if}
				{:else if survol && elements.get(survol)}
					<div class="tq__surtitre">{registres.find((r) => r.id === elements.get(survol).registre)?.nom ?? 'Se rencontrent ici'}</div>
					<p>{elements.get(survol).texte}</p>
				{:else if survolCommune && parCode.get(survolCommune)}
					{@const c = parCode.get(survolCommune)}
					<div class="tq__surtitre">Commune</div>
					<b>{c.n}</b>
					{#if cibleCommune(c.c)}<p>{cibleCommune(c.c).texte}</p>{/if}
				{/if}
			</div>
		{/if}

		<div class="tq__zoom">
			<button type="button" aria-label="Rapprocher" onclick={() => zoomer(1.5)}>+</button>
			<button type="button" aria-label="Éloigner" onclick={() => zoomer(1 / 1.5)}>−</button>
			<button type="button" aria-label="Recadrer sur {t.nom}" title="Recadrer" onclick={recadrer}><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M1.5 5V1.5H5M9 1.5h3.5V5M12.5 9v3.5H9M5 12.5H1.5V9" fill="none" stroke="currentColor" stroke-width="1.5" /></svg></button>
		</div>

		{#if fil.length}
			<div class="tq__fil">
				<span class="tq__titre-fil">Fil d'enquête</span>
				{#each fil as id (id)}
					<button type="button" class="tq-jeton" class:tq-jeton--actif={id === sel} onclick={() => choisir(id)}>
						{#if acteurs[id]}{@render mini(id, 18)}{/if}<span>{nomDe(id)}</span>
					</button>
				{/each}
			</div>
		{/if}
		{#if !donnees && !echec}<p class="tq__chargement">Chargement de la planche…</p>{/if}
		{#if echec}<p class="tq__chargement">La planche de ce territoire n'a pas pu être chargée.</p>{/if}
	</div>

	<aside class="tq__panneau" aria-label="Panneau">
		<div class="tq__onglets" role="tablist">
			{#each [['situation', 'Situation'], ['reseau', 'Réseau'], ['fiche', 'Fiche']] as [id, nom] (id)}
				<button type="button" role="tab" aria-selected={onglet === id} onclick={() => (onglet = id)}>{nom}</button>
			{/each}
		</div>
		<div class="tq__contenu" role="tabpanel">
			{#if !pl}
				<p class="tq__vide">{echec ? 'Planche indisponible.' : 'Chargement…'}</p>
			{:else if onglet === 'situation'}
				<div class="tq__entete">
					<small>Planche · {t.nom}</small>
					<h2>{pl.titre}</h2>
					<p>{pl.question}</p>
				</div>
				<p class="tq__principe">La carte rapproche, l'agent conclut : aucune note, aucun classement, aucune prévision. Chaque ligne porte sa source ; ce qui manque est dit « à charger ».</p>
				{#each rencontres as e (e.id)}
					<!-- svelte-ignore a11y_no_static_element_interactions -->
					<div class="tq__rencontre" class:tq__rencontre--reliee={foyer && relies.has(e.id)} onpointerenter={() => (survol = e.id)} onpointerleave={() => (survol = null)}>
						<small><svg width="13" height="13" viewBox="0 0 16 16" aria-hidden="true">{@html ICONES.rapprochements}</svg> Se rencontrent ici</small>
						<p>{e.texte}</p>
						{@render source(e.source)}
					</div>
				{/each}
				{#each registres.filter((r) => actifs[r.id]) as r (r.id)}
					{@const c = compte(r.id)}
					<section class="tq__bloc">
						<h3>
							<span class="tq-registre__ico"><svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">{@html ICONES[r.id]}</svg></span>{r.nom}
							<small>· {r.question}</small><span class="tq__n">{c.n}</span>
						</h3>
						{#if r.id === 'acteurs'}
							{#each groupesRoles as [role, ids] (role)}
								<div class="tq__groupe-role">
									<div><span class="tq-puce" style="border-color: var(--r-{role})"></span>{nomsRoles[role] ?? ROLES_COURTS[role]}</div>
									<div class="tq-chips">{#each ids as id (id)}{@render chip(id)}{/each}</div>
								</div>
							{/each}
						{/if}
						{#if r.id === 'calendrier'}
							{#each [...pl.calendrier].reverse().slice(0, 12) as ev, i (i)}
								<!-- svelte-ignore a11y_no_static_element_interactions -->
								<div class="tq-ligne" class:tq-ligne--reliee={foyer && evRelie(ev)} onpointerenter={() => (survolEv = ev)} onpointerleave={() => (survolEv = null)}>
									<button type="button" class="tq-ligne__texte" onclick={() => ev.liens?.[0] && choisir(ev.liens[0])}
										><b>{dateFr(ev.date, ev.precision)}</b> · {ev.texte}</button
									>
									{@render source(ev.source, ev.detail)}
								</div>
							{/each}
							{#if pl.calendrier.length > 12}<p class="tq-discret">{pl.calendrier.length - 12} dates plus anciennes sur la frise.</p>{/if}
						{/if}
						{#each pl.elements.filter((e) => e.registre === r.id) as e (e.id)}
							{@render ligne(e)}
						{:else}
							{#if r.id !== 'acteurs' && r.id !== 'calendrier'}
								<div class="tq-ligne tq-ligne--manque">Rien de connu dans les sources chargées pour ce registre.<span class="tq-src">Ce n'est pas « rien » : la source reste à trouver.</span></div>
							{/if}
						{/each}
					</section>
				{/each}
			{:else if onglet === 'reseau'}
				<div class="tq__entete">
					<small>Réseau · {t.nom}</small>
					<h2>Qui est en jeu, et à quel titre</h2>
					<p>Un trait par rôle documenté, dans un registre ou par la loi. Trait plein : rôle principal ; tireté : rôle de plus.</p>
				</div>
				<svg class="tq-reseau" class:tq-reseau--survol={survolRole || (survol && acteurs[survol])} viewBox="0 0 384 {reseau.haut}" role="img" aria-label="Réseau des acteurs de la planche">
					{#each reseau.aretes as a (a.id + a.r)}
						<path
							class="tq-arete"
							class:tq-arete--allumee={survolRole === a.r || survol === a.id || sel === a.id}
							d={a.d}
							style="stroke: var(--r-{a.r})"
							stroke-dasharray={a.principal ? undefined : '3 3'}
						/>
					{/each}
					{#each reseau.roles as x (x.r)}
						<!-- svelte-ignore a11y_no_static_element_interactions -->
						<g onpointerenter={() => (survolRole = x.r)} onpointerleave={() => (survolRole = null)}>
							<rect x="4" y={x.y - 13} width={reseau.xr + 6} height="26" rx="13" class="tq-role-noeud" style="stroke: var(--r-{x.r})" />
							<text x={4 + (reseau.xr + 6) / 2} y={x.y + 4} text-anchor="middle" class="tq-role-texte" style="fill: var(--r-{x.r})">{ROLES_COURTS[x.r]} · {x.n}</text>
						</g>
					{/each}
					{#each reseau.noeuds as n (n.id)}
						<!-- svelte-ignore a11y_click_events_have_key_events -->
						<g
							class="tq-noeud"
							class:tq-choisi={sel === n.id}
							transform="translate({reseau.xa},{n.y})"
							role="button"
							tabindex="0"
							aria-label={acteurs[n.id].nom}
							data-id={n.id}
							onclick={() => choisir(n.id)}
							onpointerenter={() => (survol = n.id)}
							onpointerleave={() => (survol = null)}
						>
							<g transform="scale(.78)">{@render embleme(n.id, 13)}</g>
							<text class="tq-noeud__nom" x="17" y="4">{nomCourt(acteurs[n.id])}</text>
						</g>
					{/each}
				</svg>
				<section class="tq__bloc">
					<h3>
						<span class="tq-registre__ico"><svg width="14" height="14" viewBox="0 0 16 16" aria-hidden="true">{@html ICONES.rapprochements}</svg></span>Liens entre acteurs<span class="tq__n">{pl.liens.length}</span>
					</h3>
					<ul class="tq__liens">
						{#each pl.liens as l, i (i)}
							<li>
								<b>{nomCourt(acteurs[l.de])}</b>
								{l.texte}
								<b>{nomCourt(acteurs[l.vers])}</b><span class="tq-nature">{l.nature === 'legal' ? 'prévu par la loi' : 'déclaré au registre'}</span>
							</li>
						{:else}
							<li>Aucun lien documenté entre les pièces de cette planche.</li>
						{/each}
					</ul>
					<p class="tq__principe">« Qui d'autre est concerné ? » : les voisins dans le graphe. Les dépendances que rien ne documente ne sont pas tracées.</p>
				</section>
			{:else if !sel}
				<p class="tq__vide">Choisissez une pièce, un lieu, une ligne ou une date : sur la carte, dans le réseau ou dans la situation.<br /><br />Chaque pièce a la même fiche : rôles, décisionnaires, contacts, relations, dates et sources.</p>
			{:else if acteurs[sel]}
				{@const a = acteurs[sel]}
				{@const sesElements = (pieces[sel]?.elements ?? []).map((x) => elements.get(x)).filter(Boolean)}
				{@const personnes = sesElements.flatMap((e) => e.personnes ?? []).filter((p, i, l) => l.findIndex((q) => q.nom === p.nom && q.fonction === p.fonction) === i)}
				{@const relations = (pl.liens ?? []).filter((l) => l.de === sel || l.vers === sel)}
				{@const dates = evenementsDe(sel)}
				{@const ct = a.contact ?? {}}
				{@const page = lienPage(a.page)}
				<div class="tq-fiche__tete">
					<svg width="60" height="60" viewBox="-24 -24 48 48" aria-hidden="true">{@render embleme(sel, 16)}</svg>
					<div>
						<h2>{a.nom}</h2>
						<p>{a.nature || FAMILLES[a.famille]}</p>
						<div class="tq__roles">{#each rolesDe(sel) as r (r)}<span class="tq-etiq-role" style="--c: var(--r-{r})">{ROLES_COURTS[r]}</span>{/each}</div>
					</div>
				</div>
				{#if a.photo}
					<figure class="tq-fiche__photo">
						<img src={resolve('/photos/[ref].jpg', { ref: a.photo.ref })} alt={a.photo.nom} width="360" height="200" loading="lazy" decoding="async" />
						<figcaption>{a.photo.nom} · <a href={a.photo.page} target="_blank" rel="noopener">{a.photo.auteur}, {a.photo.licence}</a></figcaption>
					</figure>
				{/if}
				{#if sesElements.filter((e) => e.registre !== 'regles').length}
					<div class="tq-rubrique">
						<h4>Rôles <span>dans cette planche</span></h4>
						{#each sesElements.filter((e) => e.registre !== 'regles') as e (e.id)}{@render ligne(e)}{/each}
					</div>
				{/if}
				{#if personnes.length}
					<div class="tq-rubrique">
						<h4>Décisionnaires <span>élus, nommés par leur fonction</span></h4>
						{#each personnes as p, i (i)}
							<div class="tq-personne">
								<span class="tq-initiales" title="Initiales : pas de photo de personne (décision 13)">{initiales(p.nom)}</span>
								<div>
									<b>{p.nom}</b><br /><span class="tq-discret">{p.fonction}{p.depuis ? ` · depuis le ${dateFr(p.depuis)}` : ''}</span>
									<br />{@render source(p.source)}{#if p.hatvp}<span class="tq-src"> · <a href={p.hatvp} target="_blank" rel="noopener">déclarations à la HATVP</a></span>{/if}
								</div>
							</div>
						{/each}
					</div>
				{/if}
				{#if ct.adresse || ct.telephone || ct.site || ct.fiche || ct.organigramme || page || a.lien}
					<div class="tq-rubrique">
						<h4>Services et contacts</h4>
						<dl class="tq-contact">
							{#if ct.adresse}<dt>Adresse</dt><dd>{ct.adresse}</dd>{/if}
							{#if ct.telephone}<dt>Téléphone</dt><dd>{ct.telephone}</dd>{/if}
							{#if ct.site}<dt>Site</dt><dd><a href={ct.site} target="_blank" rel="noopener">{site(ct.site)}</a></dd>{/if}
							{#if ct.fiche}<dt>Annuaire</dt><dd><a href={ct.fiche} target="_blank" rel="noopener">fiche de l'annuaire de l'administration</a></dd>{/if}
							{#if ct.organigramme}<dt>Organigramme</dt><dd><a href={ct.organigramme} target="_blank" rel="noopener">page publiée</a></dd>{/if}
							{#if a.lien}<dt>Répertoire</dt><dd><a href={a.lien} target="_blank" rel="noopener">{site(a.lien)}</a></dd>{/if}
							{#if page}<dt>Sa carte</dt><dd><a href={page} data-sveltekit-reset="false">ouvrir la carte de ce territoire</a></dd>{/if}
						</dl>
					</div>
				{/if}
				{#if relations.length || (a.perimetre?.length ?? 0) > 1}
					<div class="tq-rubrique">
						<h4>Relations <span>membre de, contrôle</span></h4>
						{#each relations as l, i (i)}
							{@const autre = l.de === sel ? l.vers : l.de}
							<div class="tq-ligne">
								{l.de === sel ? l.texte : `← ${l.texte}`}
								{#if acteurs[autre]}{@render chip(autre)}{/if}
								<span class="tq-src">{l.nature === 'legal' ? 'Prévu par la loi' : ''}{#if l.nature !== 'legal'}{@render source(l.source)}{/if}</span>
							</div>
						{/each}
						{#if (a.perimetre?.length ?? 0) > 1}<div class="tq-ligne">{a.perimetre.length} communes dans son périmètre, surlignées sur la carte.</div>{/if}
					</div>
				{/if}
				<div class="tq-rubrique">
					<h4>Dates <span>mandats, conventions, marchés</span></h4>
					{#each dates as ev, i (i)}
						<div class="tq-ligne"><b>{dateFr(ev.date, ev.precision)}</b> · {ev.texte}{@render source(ev.source, ev.detail)}</div>
					{/each}
					<div class="tq-ligne tq-ligne--manque">Renouvellement de l'assemblée, documents en révision, fins de conventions.<span class="tq-src">À charger · registre des échéances légales</span></div>
				</div>
				{#if a.siege}
					<div class="tq-rubrique">
						<h4>Position</h4>
						<div class="tq-ligne">
							{a.siege.precision === 'adresse' ? 'Siège placé à son adresse publiée.' : 'Siège placé au centre de sa commune : l’adresse reste à charger.'}{@render source(a.siege.source)}
						</div>
					</div>
				{/if}
			{:else if lieux.get(sel)}
				{@const l = lieux.get(sel)}
				<div class="tq-fiche__tete">
					<svg width="60" height="60" viewBox="-14 -14 28 28" aria-hidden="true">{@render glyphe(l.type, l.approche)}</svg>
					<div><h2>{l.nom}</h2><p>{TYPES_LIEUX[l.type] ?? l.type}</p></div>
				</div>
				<div class="tq-rubrique">
					<h4>Ce qu'on sait</h4>
					<div class="tq-ligne">{l.detail ?? ''}{@render source(l.source)}{#if l.lien}<span class="tq-src"><a href={l.lien} target="_blank" rel="noopener">fiche publiée</a></span>{/if}</div>
				</div>
				<div class="tq-rubrique">
					<h4>Position</h4>
					<div class="tq-ligne">{l.approche ? 'Approchée : le signe est posé au centre de la commune ; la position exacte est à charger.' : 'Coordonnées publiées par la source.'}</div>
				</div>
				<div class="tq-rubrique">
					<h4>Relié à</h4>
					{#each l.liens ?? [] as x (x)}{#if elements.get(x)}{@render ligne(elements.get(x))}{/if}{/each}
				</div>
			{:else if elements.get(sel)}
				{@const e = elements.get(sel)}
				{@const reg = registres.find((r) => r.id === e.registre)}
				<div class="tq__entete">
					<small>{reg?.nom ?? 'Se rencontrent ici'}{e.role ? ` · ${nomsRoles[e.role] ?? e.role}` : ''}</small>
					<p class="tq-fiche__texte">{e.texte}</p>
					{#if e.fondement}<p class="tq-src">{#if e.lien}<a href={e.lien} target="_blank" rel="noopener">{e.fondement}</a>{:else}{e.fondement}{/if}</p>{/if}
					{#if e.lien && !e.fondement}<p class="tq-src"><a href={e.lien} target="_blank" rel="noopener">texte sur Légifrance</a></p>{/if}
					{@render source(e.source, e.periode)}
				</div>
				{#if e.competences?.length}
					<div class="tq-rubrique"><h4>Compétences</h4><ul class="tq__puces">{#each e.competences as c, i (i)}<li>{c}</li>{/each}</ul></div>
				{/if}
				{#if e.details?.length}
					<div class="tq-rubrique"><h4>Comment</h4><ul class="tq__puces">{#each e.details as x, i (i)}<li>{typeof x === 'string' ? x : (x.texte ?? '')}</li>{/each}</ul></div>
				{/if}
				{#if e.liste?.length}
					<div class="tq-rubrique">
						<h4>Liste <span>{e.liste.length}</span></h4>
						<ul class="tq__puces">{#each e.liste as x, i (i)}<li>{#if x.lien}<a href={x.lien} target="_blank" rel="noopener">{x.nom}</a>{:else}{x.nom}{/if}{#if x.detail}<small> · {x.detail}</small>{/if}</li>{/each}</ul>
					</div>
				{/if}
				{@const lies = [...new Set([...(e.acteurs ?? []), ...(e.liens ?? [])])]}
				{#if lies.some((x) => acteurs[x])}
					<div class="tq-rubrique"><h4>Acteurs</h4><div class="tq-chips">{#each lies.filter((x) => acteurs[x]) as id (id)}{@render chip(id)}{/each}</div></div>
				{/if}
				{#if lies.some((x) => lieux.get(x))}
					<div class="tq-rubrique">
						<h4>Lieux <span>{lies.filter((x) => lieux.get(x)).length}</span></h4>
						<div class="tq-chips">
							{#each lies.filter((x) => lieux.get(x)).slice(0, 40) as id (id)}
								<button type="button" class="tq-chip tq-chip--lieu" onclick={() => choisir(id)} onpointerenter={() => (survol = id)} onpointerleave={() => (survol = null)}>{lieux.get(id).nom}</button>
							{/each}
						</div>
					</div>
				{/if}
				{#if lies.some((x) => elements.get(x))}
					<div class="tq-rubrique"><h4>Relié à</h4>{#each lies.filter((x) => elements.get(x)) as x (x)}{@render ligne(elements.get(x))}{/each}</div>
				{/if}
			{/if}
		</div>
	</aside>

	<footer class="tq__horloge" aria-label="Calendrier">
		<div class="tq__titre-col">
			<span>Calendrier · mandats, conventions, marchés, projets aidés</span><span>barre : année seule connue · point : date exacte</span>
		</div>
		<div class="tq__frise" bind:clientWidth={largeurFrise}>
			{#if frise}
				<svg width={frise.L} height={HAUT_FRISE} viewBox="0 0 {frise.L} {HAUT_FRISE}" role="img" aria-label="Frise des dates de la planche">
					<rect class="tq-futur" x={frise.xa} y="2" width={Math.max(0, frise.droite - frise.xa)} height={HAUT_FRISE - 18} rx="4" />
					{#each frise.graduations as g (g.a)}
						<line class="tq-graduation" x1={g.x} x2={g.x} y1="4" y2={HAUT_FRISE - 14} /><text class="tq-annee" x={g.x} y={HAUT_FRISE - 2}>{g.a}</text>
					{/each}
					{#each COULOIRS as [id, nom], i (id)}
						<text class="tq-couloir" x="0" y={frise.Y(i) + 4}>{nom}</text><line class="tq-ligne-couloir" x1="84" x2={frise.droite} y1={frise.Y(i)} y2={frise.Y(i)} />
					{/each}
					<line class="tq-aujourdhui" x1={frise.xa} x2={frise.xa} y1="0" y2={HAUT_FRISE - 14} />
					<text class="tq-aujourdhui-texte" x={frise.xa + 5} y="9">aujourd'hui</text>
					<text class="tq-a-constituer" x={frise.xa + 10} y={frise.Y(3) - 6}>registre des échéances légales à constituer</text>
					{#each frise.points as p (p.k)}
						<!-- svelte-ignore a11y_click_events_have_key_events -->
						<g
							class="tq-ev tq-ev--{p.e.registre}"
							class:tq-attenue={!evRelie(p.e)}
							role="button"
							tabindex="-1"
							aria-label="{dateFr(p.e.date, p.e.precision)} : {p.e.texte}"
							onclick={() => p.e.liens?.[0] && choisir(p.e.liens[0])}
							onpointerenter={() => (survolEv = p.e)}
							onpointerleave={() => (survolEv = null)}
						>
							{#if p.barre}<rect x={p.x} y={p.y - 3.5} width={p.w} height="7" rx="3.5" />{:else}<circle cx={p.x} cy={p.y} r="5" />{/if}
						</g>
					{/each}
				</svg>
			{:else if pl}
				<p class="tq-discret">Aucune date connue pour cette planche dans les sources chargées ; le registre des échéances légales reste à constituer.</p>
			{/if}
		</div>
	</footer>
</section>

<style>
	/* Carte tactique : styles propres au composant (poids des autres pages, H2), sur les jetons Atlas clairs. Les
	   couleurs vives sont réservées aux rôles des pièces. */
	.tq {
		--r-competent: #0369a1;
		--r-decide: #6d28d9;
		--r-finance: #b45309;
		--r-met_en_oeuvre: #047857;
		--r-controle: #be123c;
		--tq-terre-0: #f3f1ec;
		--tq-terre-1: #e6e1d6;
		--tq-terre-2: #d9d2c2;
		--tq-trait: #d6d0c3;
		--tq-epci: #a59d8c;
		--tq-dep: #6b6455;
		display: grid;
		grid-template-columns: 236px minmax(0, 1fr) clamp(360px, 30%, 470px);
		grid-template-rows: auto minmax(0, 1fr) auto;
		grid-template-areas: 'cadre cadre cadre' 'registres carte panneau' 'horloge horloge panneau';
		width: min(1760px, 100vw - 48px);
		height: clamp(620px, 88vh, 980px);
		margin: 0 0 36px calc(50% - min(880px, 50vw - 24px));
		border: 1px solid var(--filet);
		border-radius: var(--rayon-l);
		background: var(--surface);
		box-shadow: 0 1px 2px rgba(20, 33, 61, 0.05), 0 12px 32px rgba(20, 33, 61, 0.06);
		overflow: hidden;
		font-family: var(--font-sans);
		color: var(--encre);
	}
	.tq button {
		font: inherit;
		color: inherit;
	}
	.tq a {
		color: var(--action);
	}

	/* En-tête */
	.tq__cadre {
		grid-area: cadre;
		display: flex;
		flex-wrap: wrap;
		gap: 4px 0;
		padding: 8px 12px;
		border-bottom: 1px solid var(--filet);
		background: var(--papier);
	}
	.tq__reglage {
		display: flex;
		flex-direction: column;
		justify-content: center;
		gap: 3px;
		padding: 2px 14px;
		border-right: 1px solid var(--filet);
		min-width: 0;
	}
	.tq__reglage:last-child {
		border-right: 0;
	}
	.tq__etiquette,
	.tq__titre-col {
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.tq__planches {
		display: flex;
		gap: 4px;
		flex-wrap: wrap;
	}
	.tq__planches button {
		border: 1px solid var(--filet);
		background: var(--surface);
		border-radius: var(--rayon-pilule);
		padding: 3px 12px;
		font-size: 14px;
		font-weight: 600;
		cursor: pointer;
	}
	.tq__planches button:hover {
		border-color: var(--action);
	}
	.tq__planches button[aria-checked='true'] {
		background: var(--action);
		border-color: var(--action);
		color: #fff;
	}
	.tq__echelles {
		display: flex;
		align-items: center;
		gap: 6px;
		flex-wrap: wrap;
		font-size: 14px;
	}
	.tq__echelles > span[aria-hidden] {
		color: var(--encre-3);
	}
	.tq__echelle {
		padding: 1px 6px;
		border-radius: var(--rayon-s);
		color: var(--encre-2);
	}
	a.tq__echelle {
		color: var(--action);
	}
	.tq__echelle[aria-current='page'] {
		background: var(--action-fond);
		color: var(--encre);
		font-weight: 600;
	}
	.tq__indice {
		color: var(--encre-3);
		font-size: 13px;
	}

	/* Registres */
	.tq__registres {
		grid-area: registres;
		border-right: 1px solid var(--filet);
		background: var(--papier);
		overflow-y: auto;
		padding: 12px 10px 16px;
		min-height: 0;
	}
	.tq__titre-col {
		display: flex;
		justify-content: space-between;
		gap: 8px;
		margin: 0 4px 6px;
	}
	.tq-registre {
		display: grid;
		grid-template-columns: 24px minmax(0, 1fr) 28px;
		align-items: center;
		gap: 7px;
		width: 100%;
		padding: 7px 6px;
		border: 0;
		border-radius: var(--rayon-m);
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.tq-registre:hover {
		background: var(--surface-sourde);
	}
	.tq-registre__ico {
		display: inline-grid;
		place-items: center;
		width: 24px;
		height: 24px;
		border-radius: var(--rayon-m);
		background: var(--surface-sourde);
		color: var(--encre-2);
		flex: none;
	}
	.tq-registre b {
		display: flex;
		justify-content: space-between;
		gap: 6px;
		font-size: 14px;
	}
	.tq-registre small {
		display: block;
		font-size: 12px;
		color: var(--encre-3);
	}
	.tq-registre__compte {
		font-weight: 600;
		font-size: 13px;
		font-variant-numeric: tabular-nums;
		color: var(--encre-2);
	}
	.tq-registre small em {
		font-style: normal;
		white-space: nowrap;
	}
	.tq-interrupteur {
		position: relative;
		width: 28px;
		height: 16px;
		border-radius: var(--rayon-pilule);
		background: var(--filet-fort);
		transition: background 0.15s;
	}
	.tq-interrupteur::after {
		content: '';
		position: absolute;
		top: 2px;
		left: 2px;
		width: 12px;
		height: 12px;
		border-radius: 50%;
		background: var(--surface);
		transition: transform 0.15s;
	}
	.tq-registre[aria-pressed='true'] .tq-interrupteur {
		background: var(--action);
	}
	.tq-registre[aria-pressed='true'] .tq-interrupteur::after {
		transform: translateX(12px);
	}
	.tq-registre[aria-pressed='false'] b,
	.tq-registre[aria-pressed='false'] .tq-registre__compte {
		color: var(--encre-3);
	}
	.tq__attente {
		color: var(--encre-3);
		font-size: 13px;
		margin: 8px 6px;
	}
	.tq__sans,
	.tq__legende {
		margin-top: 12px;
		padding-top: 10px;
		border-top: 1px solid var(--filet);
	}
	.tq__sans h3,
	.tq__legende h3 {
		margin: 8px 4px 6px;
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.tq__legende ul {
		display: grid;
		grid-template-columns: 1fr;
		gap: 4px;
		margin: 0;
		padding: 0 4px;
		list-style: none;
	}
	.tq__legende li {
		display: flex;
		align-items: center;
		gap: 6px;
		font-size: 12.5px;
		color: var(--encre-2);
	}
	.tq-discret {
		color: var(--encre-3);
		font-size: 12.5px;
	}
	.tq-puce {
		flex: none;
		width: 11px;
		height: 11px;
		border: 2.5px solid;
		border-radius: 50%;
	}

	/* Carte */
	.tq__carte {
		grid-area: carte;
		position: relative;
		overflow: hidden;
		min-height: 0;
		background: radial-gradient(1200px 700px at 50% 45%, var(--papier) 0%, var(--carte-fond) 75%);
	}
	.tq-svg {
		position: absolute;
		inset: 0;
		width: 100%;
		height: 100%;
		display: block;
		cursor: grab;
		touch-action: none;
		user-select: none;
	}
	.tq-svg--glisse {
		cursor: grabbing;
	}
	.tq-geo path {
		vector-effect: non-scaling-stroke;
	}
	.tq-c {
		fill: var(--tq-terre-0);
		stroke: var(--tq-trait);
		stroke-width: 0.5;
		cursor: pointer;
		transition: fill 0.15s;
	}
	.tq-c--famille {
		fill: var(--tq-terre-1);
	}
	.tq-geo[data-echelle='departement'] .tq-c {
		stroke: none;
		fill: var(--tq-terre-1);
	}
	.tq-geo[data-echelle='epci'] .tq-c--membre {
		fill: var(--tq-terre-1);
		stroke: var(--tq-epci);
		stroke-width: 0.7;
	}
	.tq-c--focus {
		fill: var(--tq-terre-2);
		stroke: var(--action);
		stroke-width: 1.6;
	}
	.tq-c--survol,
	.tq-c:hover {
		fill: var(--surface);
	}
	.tq-c--perimetre {
		fill: var(--action-fond);
		stroke: rgba(31, 78, 140, 0.5);
		stroke-width: 0.8;
	}
	.tq-limites-epci {
		fill: none;
		stroke: var(--tq-epci);
		stroke-width: 1;
		pointer-events: none;
	}
	.tq-contour-epci {
		fill: none;
		stroke: var(--action);
		stroke-width: 2;
		stroke-opacity: 0.75;
		pointer-events: none;
	}
	.tq-dep {
		fill: none;
		stroke: var(--tq-dep);
		stroke-width: 1.6;
		pointer-events: none;
	}
	.tq-etiquette {
		font-size: 11.5px;
		fill: var(--encre-2);
		paint-order: stroke;
		stroke: var(--carte-fond);
		stroke-width: 3px;
		stroke-linejoin: round;
		pointer-events: none;
	}
	.tq-etiquette--faible,
	.tq-etiquette--voisine {
		fill: var(--encre-3);
		font-size: 11px;
	}
	.tq-emb {
		cursor: pointer;
		transition: opacity 0.15s;
	}
	.tq-emb:focus {
		outline: none;
	}
	.tq-emb:focus-visible .tq-forme {
		stroke-width: 3.6;
	}
	.tq-forme {
		fill: var(--surface);
		stroke: var(--c);
		stroke-width: 2.4;
	}
	.tq-forme--legende {
		--c: var(--encre-2);
		stroke-width: 2.6;
	}
	.tq-anneau {
		fill: none;
		stroke: var(--c);
		stroke-width: 1;
		opacity: 0.7;
	}
	.tq-emb__court {
		fill: var(--c);
		font-weight: 700;
		letter-spacing: 0.03em;
		text-anchor: middle;
		dominant-baseline: central;
		pointer-events: none;
	}
	.tq-emb__nom {
		font-size: 11px;
		font-weight: 600;
		fill: var(--encre);
		paint-order: stroke;
		stroke: var(--carte-fond);
		stroke-width: 3px;
		stroke-linejoin: round;
		pointer-events: none;
	}
	.tq-choisi .tq-forme,
	.tq-emb:hover .tq-forme {
		filter: url(#tq-halo);
		stroke-width: 3.2;
	}
	.tq-attenue {
		opacity: 0.25;
	}
	.tq-attache {
		stroke: var(--encre-3);
		stroke-width: 1;
		stroke-dasharray: 2 3;
		fill: none;
	}
	.tq-point-siege {
		fill: var(--encre-2);
	}
	.tq-lieu {
		cursor: pointer;
	}
	.tq-lieu__fond {
		fill: var(--surface);
		stroke: var(--encre-2);
		stroke-width: 1.4;
	}
	.tq-lieu__fond--friche {
		fill: url(#tq-hachure);
		stroke: #b07a4a;
	}
	.tq-lieu__fond--risque {
		stroke: var(--r-controle);
	}
	.tq-approche {
		stroke-dasharray: 2.5 2;
	}
	.tq-lieu__trait {
		fill: none;
		stroke: var(--encre);
		stroke-width: 1.3;
		stroke-linecap: round;
	}
	.tq-lieu__trait--risque {
		stroke: var(--r-controle);
	}
	.tq-lieu__point {
		fill: var(--action);
		stroke: var(--surface);
		stroke-width: 1.2;
	}
	.tq-lieu--etablissement .tq-lieu__fond {
		stroke: var(--r-met_en_oeuvre);
	}
	.tq-lieu--etablissement .tq-lieu__trait {
		stroke: var(--r-met_en_oeuvre);
	}
	.tq-lieu.tq-choisi .tq-lieu__fond,
	.tq-lieu:hover .tq-lieu__fond,
	.tq-lieu.tq-choisi .tq-lieu__point,
	.tq-lieu:hover .tq-lieu__point {
		filter: url(#tq-halo);
		stroke-width: 2.2;
	}
	.tq-fil {
		fill: none;
		stroke-width: 1.6;
	}
	.tq-fil--declare {
		stroke: var(--action);
	}
	.tq-fil--legal {
		stroke: var(--encre-2);
		stroke-dasharray: 5 4;
	}
	.tq-fil__pilule {
		fill: var(--surface);
		stroke: var(--filet-fort);
	}
	.tq-fil__texte {
		font-size: 10.5px;
		fill: var(--encre);
	}
	.tq-bord__fleche {
		fill: var(--encre-2);
	}
	.tq-bord__texte {
		font-size: 11px;
		font-weight: 600;
		fill: var(--encre-2);
		paint-order: stroke;
		stroke: var(--carte-fond);
		stroke-width: 3px;
	}
	.tq__question {
		position: absolute;
		left: 12px;
		top: 12px;
		max-width: min(480px, calc(100% - 90px));
		padding: 8px 12px;
		background: color-mix(in srgb, var(--surface) 90%, transparent);
		border: 1px solid var(--filet);
		border-radius: var(--rayon-l);
		pointer-events: none;
	}
	.tq__question small,
	.tq__surtitre,
	.tq__entete small {
		display: block;
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--action);
	}
	.tq__question b {
		display: block;
		margin-top: 1px;
		font-size: 16px;
		line-height: 1.25;
		font-family: var(--font-serif);
	}
	.tq__apercu {
		position: absolute;
		right: 60px;
		top: 12px;
		width: min(300px, calc(100% - 140px));
		padding: 10px 12px;
		background: var(--surface);
		border: 1px solid var(--filet);
		border-radius: var(--rayon-l);
		box-shadow: var(--ombre-flottant);
		pointer-events: none;
		font-size: 13px;
	}
	.tq__surtitre {
		color: var(--encre-3);
	}
	.tq__apercu b {
		display: block;
		margin: 2px 0 3px;
		font-size: 14.5px;
		line-height: 1.3;
	}
	.tq__apercu p {
		margin: 3px 0 0;
		color: var(--encre-2);
	}
	.tq__roles {
		display: flex;
		flex-wrap: wrap;
		gap: 4px;
		margin-top: 5px;
	}
	.tq-etiq-role {
		display: inline-flex;
		align-items: center;
		padding: 0 8px;
		border: 1px solid var(--c);
		border-radius: var(--rayon-pilule);
		color: var(--c);
		font-size: 12px;
		white-space: nowrap;
	}
	.tq__zoom {
		position: absolute;
		right: 12px;
		top: 12px;
		display: flex;
		flex-direction: column;
		overflow: hidden;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--surface);
	}
	.tq__zoom button {
		width: 34px;
		height: 32px;
		border: 0;
		background: none;
		font-size: 17px;
		cursor: pointer;
		display: grid;
		place-items: center;
	}
	.tq__zoom button + button {
		border-top: 1px solid var(--filet);
	}
	.tq__zoom button:hover {
		color: var(--action);
	}
	.tq__fil {
		position: absolute;
		left: 12px;
		right: 12px;
		bottom: 10px;
		display: flex;
		align-items: center;
		flex-wrap: wrap;
		gap: 6px;
		pointer-events: none;
	}
	.tq__fil > * {
		pointer-events: auto;
	}
	.tq__titre-fil {
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.tq-jeton,
	.tq-chip {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		max-width: 240px;
		padding: 2px 10px 2px 3px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-pilule);
		background: var(--surface);
		font-size: 12.5px;
		cursor: pointer;
	}
	.tq-jeton span,
	.tq-chip span {
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
	}
	.tq-jeton:hover,
	.tq-chip:hover {
		border-color: var(--action);
	}
	.tq-jeton--actif {
		border-color: var(--action);
		background: var(--action-fond);
	}
	.tq-chip--eteint {
		opacity: 0.4;
	}
	.tq-chip--lieu {
		padding-left: 10px;
	}
	.tq-chips {
		display: flex;
		flex-wrap: wrap;
		gap: 5px;
	}
	.tq-mini {
		flex: none;
	}
	.tq__chargement {
		position: absolute;
		left: 50%;
		bottom: 18px;
		transform: translateX(-50%);
		margin: 0;
		padding: 4px 12px;
		border-radius: var(--rayon-pilule);
		background: var(--surface);
		border: 1px solid var(--filet);
		font-size: 13px;
		color: var(--encre-2);
	}

	/* Panneau */
	.tq__panneau {
		grid-area: panneau;
		display: flex;
		flex-direction: column;
		min-height: 0;
		border-left: 1px solid var(--filet);
		background: var(--surface);
	}
	.tq__onglets {
		display: flex;
		gap: 2px;
		padding: 6px 10px 0;
		border-bottom: 1px solid var(--filet);
	}
	.tq__onglets button {
		padding: 8px 12px 9px;
		margin-bottom: -1px;
		border: 0;
		border-bottom: 2px solid transparent;
		background: none;
		color: var(--encre-2);
		font-weight: 600;
		cursor: pointer;
	}
	.tq__onglets button[aria-selected='true'] {
		color: var(--encre);
		border-bottom-color: var(--action);
	}
	.tq__contenu {
		flex: 1;
		min-height: 0;
		overflow-y: auto;
		padding: 14px 16px 24px;
		font-size: 14px;
	}
	.tq__entete h2 {
		margin: 2px 0;
		font-family: var(--font-serif);
		font-size: 19px;
		line-height: 1.25;
	}
	.tq__entete p {
		margin: 0 0 10px;
		color: var(--encre-2);
	}
	.tq__principe {
		margin: 0 0 12px;
		padding: 2px 0 2px 9px;
		border-left: 2px solid var(--action-fond);
		color: var(--encre-3);
		font-size: 12.5px;
	}
	.tq__rencontre {
		margin: 0 0 12px;
		padding: 10px 12px;
		border: 1px solid var(--attention-filet);
		border-radius: var(--rayon-l);
		background: var(--attention-fond);
	}
	.tq__rencontre--reliee {
		box-shadow: 0 0 0 2px var(--attention-filet);
	}
	.tq__rencontre small {
		display: flex;
		align-items: center;
		gap: 5px;
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--attention-texte);
	}
	.tq__rencontre p {
		margin: 3px 0 0;
	}
	.tq__bloc {
		padding: 10px 0 4px;
		border-top: 1px solid var(--filet);
	}
	.tq__bloc > h3 {
		display: flex;
		align-items: center;
		gap: 8px;
		margin: 0 0 6px;
		font-size: 14px;
	}
	.tq__bloc > h3 small {
		font-weight: 400;
		color: var(--encre-3);
	}
	.tq__n {
		margin-left: auto;
		color: var(--encre-3);
		font-variant-numeric: tabular-nums;
	}
	.tq__groupe-role {
		margin: 4px 0 8px;
	}
	.tq__groupe-role > div:first-child {
		display: flex;
		align-items: center;
		gap: 6px;
		margin-bottom: 3px;
		font-size: 12.5px;
		color: var(--encre-3);
	}
	.tq-ligne {
		margin: 0 -8px;
		padding: 6px 8px;
		border-radius: var(--rayon-m);
		line-height: 1.4;
	}
	.tq-ligne:hover {
		background: var(--surface-sourde);
	}
	.tq-ligne__texte {
		display: block;
		width: 100%;
		padding: 0;
		border: 0;
		background: none;
		text-align: left;
		cursor: pointer;
	}
	.tq-politique {
		display: inline-block;
		margin-bottom: 1px;
		font-size: 11px;
		font-weight: 700;
		letter-spacing: 0.04em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.tq-ligne--reliee {
		background: var(--action-fond);
	}
	.tq-ligne--choisie {
		box-shadow: inset 3px 0 0 var(--action);
	}
	.tq-ligne--manque {
		margin: 4px 0;
		border: 1px dashed var(--filet-fort);
		color: var(--encre-3);
	}
	.tq-src {
		display: block;
		margin-top: 1px;
		font-size: 12px;
		color: var(--encre-3);
	}
	.tq-src a {
		color: var(--encre-3);
	}
	.tq-src a:hover {
		color: var(--action);
	}
	.tq-ligne details {
		margin-top: 3px;
	}
	.tq-ligne summary {
		font-size: 12.5px;
		color: var(--encre-2);
		cursor: pointer;
	}
	.tq-ligne ul,
	.tq__puces {
		margin: 4px 0 0;
		padding-left: 16px;
		font-size: 13px;
		color: var(--encre-2);
	}
	.tq-ligne small,
	.tq__puces small {
		color: var(--encre-3);
	}
	.tq-reseau {
		display: block;
		width: 100%;
		height: auto;
	}
	.tq-arete {
		fill: none;
		stroke-width: 1.2;
		opacity: 0.55;
	}
	.tq-reseau--survol .tq-arete:not(.tq-arete--allumee) {
		opacity: 0.08;
	}
	.tq-arete--allumee {
		opacity: 1;
		stroke-width: 2.2;
	}
	.tq-role-noeud {
		fill: var(--surface);
		stroke-width: 1.4;
	}
	.tq-role-texte {
		font-size: 10.5px;
		font-weight: 700;
	}
	.tq-noeud {
		cursor: pointer;
	}
	.tq-noeud__nom {
		font-size: 11.5px;
		fill: var(--encre-2);
	}
	.tq-noeud:hover .tq-noeud__nom,
	.tq-noeud.tq-choisi .tq-noeud__nom {
		fill: var(--encre);
		font-weight: 600;
	}
	.tq__liens {
		margin: 6px 0 0;
		padding: 0;
		list-style: none;
	}
	.tq__liens li {
		padding: 5px 0;
		border-top: 1px solid var(--filet);
		font-size: 13px;
		color: var(--encre-2);
	}
	.tq-nature {
		margin-left: 4px;
		padding: 0 5px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-s);
		font-size: 11px;
		color: var(--encre-3);
	}
	.tq__vide {
		padding: 20px 4px;
		text-align: center;
		color: var(--encre-3);
		font-size: 13.5px;
	}
	.tq-fiche__tete {
		display: grid;
		grid-template-columns: 60px 1fr;
		gap: 12px;
		align-items: center;
	}
	.tq-fiche__tete h2 {
		margin: 0;
		font-family: var(--font-serif);
		font-size: 18px;
		line-height: 1.25;
	}
	.tq-fiche__tete p {
		margin: 2px 0 0;
		color: var(--encre-2);
		font-size: 13px;
	}
	.tq-fiche__texte {
		margin: 4px 0 2px;
		font-size: 15px;
		color: var(--encre);
	}
	.tq-fiche__photo {
		margin: 12px 0 4px;
	}
	.tq-fiche__photo img {
		display: block;
		width: 100%;
		height: 160px;
		object-fit: cover;
		border-radius: var(--rayon-l);
	}
	.tq-fiche__photo figcaption {
		margin-top: 3px;
		font-size: 11.5px;
		color: var(--encre-3);
	}
	.tq-rubrique {
		padding: 9px 0 5px;
		border-top: 1px solid var(--filet);
		margin-top: 8px;
	}
	.tq-rubrique h4 {
		display: flex;
		align-items: baseline;
		gap: 6px;
		margin: 0 0 4px;
		font-size: 11px;
		letter-spacing: 0.08em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.tq-rubrique h4 span {
		font-weight: 400;
		letter-spacing: 0;
		text-transform: none;
		font-size: 12px;
	}
	.tq-personne {
		display: grid;
		grid-template-columns: 34px 1fr;
		gap: 9px;
		align-items: center;
		margin: 5px 0;
	}
	.tq-initiales {
		display: grid;
		place-items: center;
		width: 34px;
		height: 34px;
		border: 1px solid var(--filet);
		border-radius: 50%;
		background: var(--surface-sourde);
		font-size: 12px;
		font-weight: 700;
		color: var(--encre-2);
	}
	.tq-contact {
		display: grid;
		grid-template-columns: 92px 1fr;
		gap: 2px 8px;
		margin: 0;
		font-size: 13px;
	}
	.tq-contact dt {
		color: var(--encre-3);
	}
	.tq-contact dd {
		margin: 0;
		overflow-wrap: anywhere;
	}

	/* Calendrier */
	.tq__horloge {
		grid-area: horloge;
		min-width: 0;
		padding: 8px 14px 6px;
		border-top: 1px solid var(--filet);
		background: var(--papier);
	}
	.tq__frise {
		min-width: 0;
		overflow: hidden;
	}
	.tq__frise svg {
		display: block;
	}
	.tq-annee {
		font-size: 10.5px;
		fill: var(--encre-3);
		text-anchor: middle;
	}
	.tq-graduation {
		stroke: var(--filet);
	}
	.tq-couloir {
		font-size: 11px;
		fill: var(--encre-3);
	}
	.tq-ligne-couloir {
		stroke: var(--filet);
		stroke-dasharray: 1 3;
	}
	.tq-futur {
		fill: var(--surface-sourde);
	}
	.tq-aujourdhui {
		stroke: var(--action);
		stroke-width: 1.5;
	}
	.tq-aujourdhui-texte {
		font-size: 10.5px;
		font-weight: 700;
		fill: var(--action);
	}
	.tq-a-constituer {
		font-size: 11px;
		font-style: italic;
		fill: var(--encre-3);
	}
	.tq-ev {
		cursor: pointer;
	}
	.tq-ev circle,
	.tq-ev rect {
		stroke: var(--papier);
		stroke-width: 1.5;
	}
	.tq-ev--projets {
		fill: var(--r-met_en_oeuvre);
	}
	.tq-ev--moyens {
		fill: var(--r-finance);
	}
	.tq-ev--acteurs {
		fill: var(--r-decide);
	}
	.tq-ev--calendrier {
		fill: var(--action);
	}
	.tq-ev rect {
		opacity: 0.6;
	}
	.tq-ev:hover circle,
	.tq-ev:hover rect {
		stroke: var(--encre);
	}
	.tq-large {
		grid-column: 1 / -1;
	}

	@media (max-width: 1100px) {
		/* Sur un écran étroit : la carte d'abord, puis le panneau, les registres et le calendrier. */
		.tq {
			display: flex;
			flex-direction: column;
			height: auto;
			width: auto;
			margin: 0 0 32px;
		}
		.tq__carte {
			order: 1;
			height: 64vh;
			min-height: 420px;
			flex: none;
		}
		.tq__panneau {
			order: 2;
		}
		.tq__registres {
			order: 3;
			display: grid;
			grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
			gap: 0 8px;
		}
		.tq__registres > :not(.tq-registre) {
			grid-column: 1 / -1;
		}
		.tq__legende {
			display: none;
		}
		.tq__horloge {
			order: 4;
		}
		.tq__registres,
		.tq__panneau {
			border: 0;
			border-top: 1px solid var(--filet);
		}
		.tq__registres {
			max-height: none;
		}
		.tq__contenu {
			max-height: 70vh;
		}
		.tq__apercu {
			display: none;
		}
		.tq__reglage {
			border-right: 0;
			padding: 2px 4px;
		}
	}
	@media (prefers-reduced-motion: reduce) {
		.tq * {
			transition: none !important;
		}
	}
</style>
