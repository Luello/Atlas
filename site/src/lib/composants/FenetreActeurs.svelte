<script>
	// Fenêtre « Acteurs » (demande de T du 20 novembre 2026) : une grande fenêtre ouverte depuis le thème lu sur la carte,
	// dont l'onglet « Acteurs » du panneau est la porte d'entrée. Cinq questions d'agent : qui intervient, qui peut
	// décider de quoi, comment les acteurs sont liés, comment se prend une décision, sur quelles informations s'appuyer.
	// Chaque relation est typée (famille, type), sourcée (registre ou article de loi) et qualifiée (degré de certitude),
	// d'après proto/reseau.py et contenus/reseau.yaml. Trois profondeurs : liens directs, acteurs clés d'une politique,
	// chemin institutionnel jusqu'à un acteur choisi. Rien n'est deviné : ce qu'aucune source ne montre est dit manquant.
	// Suite de la demande (20 novembre) : la fenêtre lit le thème étudié sur la carte et, au choix, une de ses questions.
	// « Qui intervient ? » montre les acteurs clés et six rangées de rôles (tableau assemblé par src/lib/acteurs-theme.js),
	// chaque acteur avec sa vignette (la maquette de la carte : forme, toit, socle) ; « Comment sont-ils liés ? » un
	// organigramme par échelon, de l'État au terrain, dont chaque trait dit en mots ce qui lie deux acteurs.
	import { onMount, tick, untrack } from 'svelte';
	import { resolve } from '$app/paths';
	import { ECHELONS } from '../acteurs-theme.js';
	import ChaineActeurs from './ChaineActeurs.svelte';
	import Provenance from './Provenance.svelte';
	import {
		FAMILLES, GROUPES_ACTEURS, ROLE_COURT, ROLE_SUBI, SIGNE_CERTITUDE,
		acteurDe, chemin, date, groupeDe, nomDe, pluriel, relationsPour, resume
	} from '../reseau.js';

	let {
		x, commun, t, echelle, elus = [], population = null,
		politique: politiqueInitiale = null, politiquesQuestion = [], vue: vueInitiale = 'intervient',
		themes = [], theme = $bindable(null), question = $bindable(null), tableau = null, chargement = false, vignette = null,
		contexte = '', lien, montrer, fermer
	} = $props();

	const QUESTIONS = [
		['intervient', 'Qui intervient ?'],
		['decide', 'Qui peut décider de quoi ?'],
		['liens', 'Comment sont-ils liés ?'],
		['circuit', 'Comment se prend une décision ?'],
		['sources', 'Sur quoi s’appuyer ?']
	];
	const defs = $derived(commun.reseau ?? {});
	const types = $derived(defs.types ?? {});
	const focal = $derived(x.reseau?.focal);
	const blasonsVus = $derived(Boolean(tableau && (tableau.soi?.blason || [...tableau.cartes.values()].some((c) => c.blason))));
	const themeCourant = $derived(themes.find((m) => m.id === theme) ?? null);
	const questionCourante = $derived(themeCourant?.questions.find((q) => q.id === question) ?? null);
	const polsTheme = $derived([...new Set((questionCourante ? [questionCourante] : (themeCourant?.questions ?? [])).flatMap((q) => q.politiques))]);
	// Les politiques du thème (ou de la question choisie) d'abord, puis les autres.
	const politiques = $derived.by(() => {
		const q = polsTheme.length ? polsTheme : (politiquesQuestion ?? []);
		return [...x.politiques.filter((p) => q.includes(p.id)), ...x.politiques.filter((p) => !q.includes(p.id))];
	});

	let vue = $state(untrack(() => vueInitiale));
	let politique = $state(untrack(() => politiqueInitiale ?? politiquesQuestion?.[0] ?? x.politiques[0]?.id));
	// Un autre thème, une autre question : la politique lue devient la première du thème si elle n'en est pas.
	$effect(() => {
		const l = polsTheme;
		untrack(() => {
			if (l.length && !l.includes(politique)) politique = l[0];
		});
	});
	let modeLiens = $state('organigramme'); // organigramme, liste ou chemin
	let cible = $state(null);
	let familles = $state(new Set(FAMILLES.filter((f) => f !== 'terrain')));
	let selection = $state(null); // { acteur } ou { de, vers }
	let enListe = $state(false);
	let circuitId = $state(null);
	let ouvertes = $state(new Set()); // rangées de « Qui intervient ? » dépliées au-delà des premiers acteurs
	let bandesOuvertes = $state(new Set()); // échelons de l'organigramme dépliés
	let titreEl = $state();

	onMount(() => {
		tick().then(() => titreEl?.focus());
	});

	const famille = (r) => types[r.type]?.famille;
	const nom = (id) => nomDe(id, x, commun);
	const acteur = (id) => acteurDe(id, x, commun);
	const titrePol = (id) => commun.politiques?.[id]?.titre ?? id;
	const minuscule = (s) => (s ? s.charAt(0).toLocaleLowerCase('fr') + s.slice(1) : s);
	const sourceDe = (s) => (s === 'droit' ? null : commun.sources?.[s]);
	const familleSource = (s) => (s === 'droit' ? 'droit' : (commun.sources?.[s]?.famille ?? null));

	const toutes = $derived(relationsPour(x, politique));
	const filtrees = $derived(toutes.filter((r) => familles.has(famille(r))));
	const resumeIci = $derived(resume(x, commun, politique));
	const lectureEchelle = $derived(echelle === 'commune' ? 'la commune' : echelle === 'epci' ? "l'intercommunalité" : 'le département');

	function choisirActeur(id) {
		selection = selection?.acteur === id ? null : { acteur: id };
	}
	function voirChemin(id) {
		vue = 'liens';
		modeLiens = 'chemin';
		cible = id;
		selection = { acteur: id };
	}
	function basculerFamille(f) {
		const n = new Set(familles);
		n.has(f) ? n.delete(f) : n.add(f);
		familles = n;
	}
	function changerTheme() {
		question = null;
		selection = null;
		cible = null;
		ouvertes = new Set();
		bandesOuvertes = new Set();
	}
	function clavier(ev) {
		if (ev.key === 'Escape') {
			ev.stopPropagation();
			if (selection) selection = null;
			else fermer();
		}
	}

	// ------------------------------------------------------------------ 1. Qui intervient ?
	// Chaque acteur relié au territoire pour la politique lue, rangé par groupe, avec son rôle vu d'ici.
	const intervenants = $derived.by(() => {
		const parId = new Map();
		for (const r of toutes) {
			for (const [id, autre] of [[r.de, r.vers], [r.vers, r.de]]) {
				if (id === focal) continue;
				if (!parId.has(id)) parId.set(id, { id, roles: new Map(), certitudes: new Set(), direct: false });
				const e = parId.get(id);
				// Le rôle se lit du point de vue de l'acteur : un département présidé n'est pas « Préside ».
				const lib = r.type === 'membre'
					? r.vers === id ? (r.de === focal ? ROLE_COURT.membre : `Membre par ${nom(r.de)}`) : null
					: r.de === id ? ROLE_COURT[r.type] : ROLE_SUBI[r.type];
				if (lib) {
					if (!e.roles.has(lib)) e.roles.set(lib, new Set());
					r.politiques.forEach((p) => e.roles.get(lib).add(p));
				}
				e.certitudes.add(r.certitude);
				if (autre === focal) e.direct = true;
			}
		}
		const groupes = new Map(GROUPES_ACTEURS.map(([g]) => [g, []]));
		for (const e of parId.values()) groupes.get(groupeDe(e.id))?.push(e);
		for (const l of groupes.values()) l.sort((a, b) => Number(b.direct) - Number(a.direct) || nom(a.id).localeCompare(nom(b.id), 'fr'));
		return groupes;
	});
	const lignesElus = $derived((elus ?? []).filter((v) => v.lignes?.length));

	// ------------------------------------------------------------------ 2. Qui peut décider de quoi ?
	const ORDRE_CERTITUDE = ['registre', 'droit', 'declare', 'deduit', 'incertain'];
	const exercent = (pol) => {
		const sortie = new Map();
		for (const r of x.reseau?.relations ?? []) {
			if (r.type === 'exerce_pour' && r.vers === focal && r.politiques.includes(pol.id)) {
				const avant = sortie.get(r.de);
				if (!avant || ORDRE_CERTITUDE.indexOf(r.certitude) > ORDRE_CERTITUDE.indexOf(avant)) sortie.set(r.de, r.certitude);
			}
		}
		const soi = (pol.chaine.competent ?? []).some((e) => e.acteur === focal);
		return { liste: [...sortie.entries()], soi };
	};
	const deliberent = (pol) => (pol.chaine.decide ?? []).filter((e) => e.acteur);
	const executif = $derived(lignesElus.find((v) => /^executif/.test(v.id)));
	const organigrammeUrl = $derived(acteur(focal)?.contact?.organigramme ?? null);
	const presidents = $derived(Object.entries(x.reseau?.personnes ?? {}).filter(([, p]) => p.fonctions.some((f) => f.acteur === focal)));
	const instance = $derived(
		echelle === 'commune' ? 'Conseil municipal' : echelle === 'epci' ? ((x.liens?.soi?.texte ?? '').split(' :')[0].replace(/\.$/, '') || 'Conseil communautaire') : 'Conseil départemental'
	);

	// ------------------------------------------------------------------ 3. Comment sont-ils liés ?
	// Organigramme du thème : un échelon par bande, de l'État au terrain ; dans chaque bande, le territoire, les acteurs
	// clés et ceux qui ont un lien sourcé d'abord, puis les autres jusqu'à six (le reste se déplie). Les traits sont
	// mesurés sur les cartes posées par la mise en page (elle suit la largeur de la fenêtre) ; le mot de chaque trait est
	// posé près de l'acteur qui n'est pas le territoire, pour que deux traits partis du même lieu ne se chevauchent pas.
	const PAR_BANDE = 6;
	const PAR_RANGEE = 8;
	const typeFamille = (type) => types[type]?.famille;
	const organigramme = $derived.by(() => {
		if (!tableau) return null;
		const lies = new Set(tableau.traits.flatMap((tr) => [tr.de, tr.vers]));
		const parBande = new Map(ECHELONS.map(([id]) => [id, []]));
		for (const c of [tableau.soi, ...[...tableau.cartes.values()].filter((y) => y.id !== tableau.soi.id)]) parBande.get(c.echelon)?.push(c);
		return ECHELONS.map(([id, titre]) => {
			const l = parBande.get(id).sort(
				(a, b) => Number(b.soi) - Number(a.soi) || Number(Boolean(b.cle)) - Number(Boolean(a.cle)) || Number(lies.has(b.id)) - Number(lies.has(a.id)) || Number(b.ici) - Number(a.ici) || (b.rang ?? 0) - (a.rang ?? 0) || a.nom.localeCompare(b.nom, 'fr')
			);
			const garder = (c, i) => i < PAR_BANDE || c.soi || c.cle || (l.length <= 12 && lies.has(c.id));
			const montres = bandesOuvertes.has(id) ? l : l.filter(garder);
			return { id, titre: id === 'communes' && echelle === 'commune' ? 'La commune' : titre, cartes: montres, reste: l.length - montres.length };
		}).filter((b) => b.cartes.length);
	});
	let orgEl = $state();
	let largeurOrg = $state(0);
	let positions = $state(new Map());
	let tailleOrg = $state({ w: 0, h: 0 });
	const etroit = $derived(largeurOrg > 0 && largeurOrg < 560);
	function mesurer() {
		if (!orgEl) return;
		const base = orgEl.getBoundingClientRect();
		const m = new Map();
		for (const el of orgEl.querySelectorAll('[data-noeud]')) {
			const r = el.getBoundingClientRect();
			m.set(el.dataset.noeud, { x: r.left - base.left, y: r.top - base.top, w: r.width, h: r.height });
		}
		positions = m;
		tailleOrg = { w: orgEl.scrollWidth, h: orgEl.scrollHeight };
	}
	$effect(() => {
		const encore = [organigramme, largeurOrg, selection];
		if (vue !== 'liens' || modeLiens !== 'organigramme' || !encore[0]) return;
		tick().then(mesurer);
	});
	const bezier = (t0, a, b, c, d) => (1 - t0) ** 3 * a + 3 * (1 - t0) ** 2 * t0 * b + 3 * (1 - t0) * t0 ** 2 * c + t0 ** 3 * d;
	const traitsOrg = $derived.by(() => {
		if (!tableau || etroit) return [];
		const sortie = [];
		// Deux acteurs liés par plusieurs traits (la commune membre de l'intercommunalité qui exerce pour elle) : traits
		// écartés côte à côte, mots empilés.
		const paires = new Map();
		for (const tr of tableau.traits) {
			const k = [tr.de, tr.vers].sort().join('|');
			paires.set(k, [...(paires.get(k) ?? []), tr]);
		}
		const mots = new Map();
		for (const tr of tableau.traits) {
			const pa = positions.get(tr.de);
			const pb = positions.get(tr.vers);
			if (!pa || !pb) continue;
			const soeurs = paires.get([tr.de, tr.vers].sort().join('|'));
			const dx = (soeurs.indexOf(tr) - (soeurs.length - 1) / 2) * 12;
			const a = { ...pa, x: pa.x + dx };
			const b = { ...pb, x: pb.x + dx };
			const soiDedans = tr.de === focal || tr.vers === focal;
			const fort = actif ? tr.de === actif || tr.vers === actif : soiDedans;
			let d;
			let lx;
			let ly;
			let fin = true;
			if (Math.abs(a.y - b.y) < 6) {
				const x1 = a.x + a.w / 2;
				const x2 = b.x + b.w / 2;
				d = `M${x1} ${a.y} C${x1} ${a.y - 30} ${x2} ${a.y - 30} ${x2} ${a.y}`;
				lx = (x1 + x2) / 2;
				ly = a.y - 26;
			} else {
				const haut = a.y < b.y ? a : b;
				const bas = a.y < b.y ? b : a;
				fin = bas === b;
				const x1 = haut.x + haut.w / 2;
				const y1 = haut.y + haut.h;
				const x2 = bas.x + bas.w / 2;
				const y2 = bas.y;
				const my = (y1 + y2) / 2;
				d = `M${x1} ${y1} C${x1} ${my} ${x2} ${my} ${x2} ${y2}`;
				// Le mot près de l'autre acteur : sous lui s'il est au-dessus du territoire, au-dessus de lui sinon.
				const autre = tr.de === focal ? b : tr.vers === focal ? a : null;
				if (autre === haut) {
					lx = x1;
					ly = y1 + 13;
				} else if (autre === bas) {
					lx = x2;
					ly = y2 - 6;
				} else {
					lx = bezier(0.5, x1, x1, x2, x2);
					ly = bezier(0.5, y1, my, my, y2) + 4;
				}
			}
			const ancre = `${Math.round(lx - dx)}:${Math.round(ly)}`;
			const rang = mots.get(ancre) ?? 0;
			mots.set(ancre, rang + 1);
			sortie.push({ ...tr, cle: `${tr.de}|${tr.vers}|${tr.type}`, d, lx: lx - dx, ly: ly + (ly < (a.y + b.y) / 2 ? 1 : -1) * rang * 12, fin, fort, famille: typeFamille(tr.type) });
		}
		// Les traits forts par-dessus les autres.
		return sortie.sort((p, q) => Number(p.fort) - Number(q.fort));
	});
	const famillesOrg = $derived([...new Set((tableau?.traits ?? []).map((tr) => typeFamille(tr.type)))].sort((a, b) => FAMILLES.indexOf(a) - FAMILLES.indexOf(b)));
	// En largeur étroite, pas de traits : chaque carte dit en mots ce qui la lie au territoire.
	const liensSoi = (id) => (tableau?.traits ?? []).filter((tr) => (tr.de === id && tr.vers === focal) || (tr.vers === id && tr.de === focal)).map((tr) => (tr.de === id ? `${types[tr.type]?.libelle ?? tr.mots} ${t.nom}` : `${t.nom} ${types[tr.type]?.libelle ?? tr.mots} cet acteur`));
	const carteDe = (id) => (id === tableau?.soi?.id ? tableau.soi : (tableau?.cartes.get(id) ?? null));
	const VIDE = {
		decident: 'Aucune structure compétente n’est publiée pour les politiques de ce thème.',
		etat: 'Aucun service de l’État propre à ce thème n’est rattaché à ce territoire dans l’annuaire de l’administration.',
		services: 'Aucun guichet de ce thème n’est rattaché à ce territoire dans l’annuaire de l’administration.',
		professions: 'Aucune chambre consulaire ni aucun représentant d’intérêts déclaré pour les politiques de ce thème.',
		terrain: 'Aucun établissement employeur du thème au-dessus de la tranche retenue ici, ni opérateur nommé par les sources.',
		societe: 'Pas encore disponible ici : ni association comptée ni média établi.'
	};

	const STYLE_TRAIT = {
		plein: { dash: null, w: 1.4 },
		double: { dash: null, w: 1.4, double: true },
		fleche: { dash: null, w: 1.6 },
		tirete: { dash: '6 4', w: 1.4 },
		pointille: { dash: '1.5 3.5', w: 1.9 },
		mixte: { dash: '9 3 2 3', w: 1.4 },
		fin: { dash: null, w: 0.8 }
	};
	const styleDe = (f) => STYLE_TRAIT[defs.familles?.[f]?.trait] ?? STYLE_TRAIT.plein;
	let survol = $state(null);
	const actif = $derived(survol ?? selection?.acteur ?? null);
	const comptesFamilles = $derived.by(() => {
		const c = {};
		for (const r of toutes) c[famille(r)] = (c[famille(r)] ?? 0) + 1;
		return c;
	});

	// Chemin institutionnel : vers un acteur choisi, par les maillons les plus institutionnels.
	const cibles = $derived.by(() => {
		const ids = new Set(toutes.flatMap((r) => [r.de, r.vers]));
		ids.delete(focal);
		return [...ids].sort((a, b) => GROUPES_ACTEURS.findIndex(([g]) => g === groupeDe(a)) - GROUPES_ACTEURS.findIndex(([g]) => g === groupeDe(b)) || nom(a).localeCompare(nom(b), 'fr'));
	});
	const etapesChemin = $derived(cible ? chemin(focal, cible, filtrees, types) : []);
	const libelleRelation = (r) => `${nom(r.de)} ${types[r.type]?.libelle ?? r.type} ${nom(r.vers)}`;

	// Relations d'un acteur choisi (fiche de droite), rangées par famille.
	const relationsDe = (id) => {
		const m = new Map();
		for (const r of toutes) {
			if (r.de !== id && r.vers !== id) continue;
			const f = famille(r);
			if (!m.has(f)) m.set(f, []);
			m.get(f).push(r);
		}
		return [...m.entries()].sort((a, b) => FAMILLES.indexOf(a[0]) - FAMILLES.indexOf(b[0]));
	};

	// ------------------------------------------------------------------ 4. Comment se prend une décision ?
	const circuits = $derived(
		(x.reseau?.circuits ?? []).map((c) => ({ ...c, def: defs.circuits?.find((d) => d.id === c.id) })).filter((c) => c.def)
	);
	const circuitsTries = $derived(
		[...circuits].sort((a, b) => Number(Boolean(b.def.politiques?.includes(politique))) - Number(Boolean(a.def.politiques?.includes(politique))))
	);
	const circuit = $derived(circuits.find((c) => c.id === circuitId) ?? circuitsTries[0] ?? null);
	const polCircuit = $derived.by(() => {
		const def = circuit?.def;
		if (!def?.porteur) return null;
		if (def.porteur !== 'auto') return def.porteur;
		return def.politiques?.includes(politique) ? politique : def.politiques?.[0];
	});
	const nomsListe = (ids) => {
		const n = ids.map((id) => nom(id));
		return n.length > 1 ? `${n.slice(0, -1).join(', ')} et ${n[n.length - 1]}` : (n[0] ?? '');
	};
	function quiEtape(e) {
		const a = circuit?.acteurs ?? {};
		const nomSoi = t.nom;
		switch (e.qui) {
			case 'assemblee':
				return { texte: `${instance} de ${nomSoi}`, ids: [focal] };
			case 'executif': {
				const p = presidents[0]?.[1];
				const f = p?.fonctions.find((f) => f.acteur === focal)?.fonction;
				return { texte: p ? `${f ?? (echelle === 'commune' ? 'Maire' : 'Président')} : ${p.nom}` : echelle === 'commune' ? 'Le maire' : 'Le président', ids: presidents.length ? [presidents[0][0]] : [] };
			}
			case 'porteur': {
				const ids = circuit?.porteurs?.[polCircuit] ?? [];
				return ids.length
					? { texte: `${ids.length > 1 ? 'Les assemblées de ' : 'L’assemblée de '}${nomsListe(ids)}`, ids, note: ids.length > 1 ? 'Plusieurs structures déclarent cette compétence ici ; le registre ne dit pas laquelle porte chaque acte.' : null }
					: { texte: defs.roles?.porteur, ids: [], note: 'Pas encore disponible : aucune structure compétente n’est connue ici pour cette politique.' };
			}
			case 'communes': {
				const g = acteur(a.communes?.[0]);
				const n = g?.communes?.length;
				return { texte: g ? `Les conseils municipaux ${n ? `des ${n.toLocaleString('fr-FR')} communes ` : 'des communes '}membres de ${g.nom}` : defs.roles?.communes, ids: a.communes ?? [] };
			}
			case 'operateur': {
				const ids = circuit?.operateurs?.[polCircuit] ?? [];
				return ids.length
					? { texte: nomsListe(ids), ids, note: 'Nommé comme transporteur dans les horaires publiés ; le contrat n’est pas publié.' }
					: { texte: defs.roles?.operateur, ids: [], note: 'Pas encore disponible : les contrats de concession ne sont pas chargés.' };
			}
			case 'ppa':
				return { texte: `${nomsListe(a.ppa ?? [])}, et les chambres consulaires`, ids: a.ppa ?? [] };
			default: {
				const ids = a[e.qui] ?? [];
				return { texte: ids.length ? nomsListe(ids) : (defs.roles?.[e.qui] ?? e.qui), ids };
			}
		}
	}
	// Une règle qui change avec la population : la branche qui s'applique ici, ou les deux près du seuil.
	function seuilIci(s) {
		if (!s) return null;
		const seuil = s.population ?? s[echelle];
		if (!seuil) return { textes: [s.dessous, s.dessus] };
		if (echelle === 'epci' && s.population) {
			return { textes: [s.dessous, s.dessus], note: 'Pour un groupement, la règle des communes de 3 500 habitants et plus s’applique s’il en compte au moins une.' };
		}
		if (!population) return { textes: [s.dessous, s.dessus] };
		if (Math.abs(population - seuil) / seuil < 0.05) {
			return { textes: [s.dessous, s.dessus], note: `Population proche du seuil de ${seuil.toLocaleString('fr-FR')} habitants : vérifier la population que retient la loi.` };
		}
		return { textes: [population < seuil ? s.dessous : s.dessus], note: `D’après la population affichée ici (${population.toLocaleString('fr-FR')} habitants).` };
	}

	// ------------------------------------------------------------------ 5. Sur quoi s'appuyer ?
	const sourcesUtilisees = $derived.by(() => {
		const m = new Map();
		for (const r of toutes) {
			if (r.source === 'droit') continue;
			m.set(r.source, (m.get(r.source) ?? 0) + 1);
		}
		return [...m.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
	});
	const fondements = $derived.by(() => {
		const m = new Map();
		for (const r of toutes) if (r.fondement) m.set(r.fondement, (m.get(r.fondement) ?? 0) + 1);
		return [...m.entries()].sort((a, b) => b[1] - a[1]);
	});
</script>

<svelte:window onkeydown={clavier} />

{#snippet choixPolitique()}
	<label class="fa__politique fa__politique--ligne">
		<span>Politique lue</span>
		<select bind:value={politique} onchange={() => { selection = null; cible = null; }}>
			{#each politiques as p (p.id)}<option value={p.id}>{p.titre}{polsTheme.includes(p.id) ? ' (thème étudié)' : ''}</option>{/each}
		</select>
	</label>
{/snippet}
{#snippet avatar(c, taille)}
	{#if c?.blason}<img class="fa__blason" src={resolve('/blasons/[code].png', { code: c.blason.code })} alt="" width={taille} height={taille} loading="lazy" decoding="async" title="Blason : {c.blason.auteur}, {c.blason.licence} (Wikimedia Commons)" />
	{:else if vignette && c?.avatar}{@render vignette({ kind: 'organisme', ...c.avatar }, taille, taille)}{:else}<span class="fa__avatar-vide" style:width="{taille}px" style:height="{taille}px"></span>{/if}
{/snippet}
{#snippet pastille(pe)}
	<span class="fa__initiales" class:nuancee={pe.couleur} style:--anneau={pe.couleur ?? null} title="{pe.nom}, {pe.fonction}{pe.nuance ? ` (${pe.nuance})` : ''}">{pe.initiales}</span>
{/snippet}
{#snippet carteActeur(c, grande)}
	<button type="button" class="fa__acteur" class:grande class:cle={c.cle} aria-pressed={selection?.acteur === c.id} onclick={() => choisirActeur(c.id)}>
		<span class="fa__vignette">{@render avatar(c, grande ? 46 : 36)}</span>
		<span class="fa__acteur-texte">
			<b>{c.nom}</b>
			{#if grande && c.cle}<em class="fa__pourquoi">{c.cle}</em>{/if}
			<span class="fa__role">{c.roles[0]?.texte ?? c.nature ?? ''}</span>
			<small class="fa__meta">
				{#if c.roles[0]}<i title={defs.certitudes?.[c.roles[0].certitude]?.libelle}>{SIGNE_CERTITUDE[c.roles[0].certitude] ?? ''}</i>{/if}
				{#if c.lieu}{c.ici ? c.lieu : `compétent ici, à ${c.lieu}`}{:else if !c.ici}compétent ici{/if}
				{#if c.roles.length > 1}<span>· {pluriel(c.roles.length - 1, 'autre rôle')}</span>{/if}
				{#if !grande && c.cle}<span class="fa__badge">clé</span>{/if}
			</small>
			{#if grande && c.personnes.length}
				<small class="fa__preside">{@render pastille(c.personnes[0])} {c.personnes[0].fonction} : {c.personnes[0].nom}</small>
			{/if}
		</span>
		{#if !grande && c.personnes.length}<span class="fa__personnes">{#each c.personnes.slice(0, 2) as pe (pe.id)}{@render pastille(pe)}{/each}</span>{/if}
	</button>
{/snippet}

<div class="fa" role="presentation" onclick={(ev) => ev.target === ev.currentTarget && fermer()}>
	<div class="fa__fenetre" role="dialog" aria-modal="true" aria-labelledby="fa-titre">
		<header class="fa__tete">
			<div>
				<p class="surtitre">Acteurs{contexte ? ` · ${contexte}` : ''}</p>
				<h2 id="fa-titre" class="serif" tabindex="-1" bind:this={titreEl}>{t.nom}</h2>
			</div>
			{#if themes.length}
				<label class="fa__politique">
					<span>Thème étudié</span>
					<select bind:value={theme} onchange={changerTheme}>
						{#each themes as m (m.id)}<option value={m.id}>{m.nom}</option>{/each}
					</select>
				</label>
			{/if}
			<button type="button" class="fa__fermer" aria-label="Fermer la fenêtre des acteurs" onclick={fermer}>×</button>
			{#if themeCourant?.questions.length}
				<div class="fa__sous-themes" role="group" aria-label="Questions du thème {themeCourant.nom}">
					<button type="button" aria-pressed={!question} onclick={() => { question = null; selection = null; }}>Tout le thème</button>
					{#each themeCourant.questions as q (q.id)}
						<button type="button" aria-pressed={question === q.id} onclick={() => { question = q.id; selection = null; }}>{q.nom}</button>
					{/each}
				</div>
			{/if}
		</header>

		<nav class="fa__questions" aria-label="Questions sur les acteurs">
			{#each QUESTIONS as [id, q], i (id)}
				<button type="button" aria-current={vue === id ? 'page' : undefined} onclick={() => { vue = id; selection = null; }}>
					<span class="fa__num num">{i + 1}</span>
					<span>
						<b>{q}</b>
						<small>
							{#if id === 'intervient'}{tableau ? `${pluriel(tableau.total, 'acteur')} du thème, dont ${pluriel(tableau.cles.length, 'acteur clé', 'acteurs clés')}` : `${pluriel(resumeIci.acteurs, 'acteur')} reliés au territoire`}
							{:else if id === 'decide'}{x.politiques.find((p) => p.id === politique)?.resume ?? ''}
							{:else if id === 'liens'}{tableau ? `Organigramme, ${pluriel(tableau.traits.length, 'lien sourcé', 'liens sourcés')}` : `${pluriel(resumeIci.relations, 'relation')}, ${pluriel(resumeIci.familles, 'famille')}`}
							{:else if id === 'circuit'}{resumeIci.circuits ? pluriel(resumeIci.circuits, 'circuit') : 'Pas encore disponible ici'}
							{:else}{pluriel(resumeIci.sources, 'source')} et la loi{/if}
						</small>
					</span>
				</button>
			{/each}
		</nav>

		<div class="fa__corps" class:avec-fiche={selection}>
			<section class="fa__contenu" aria-live="polite">
				{#if vue === 'intervient'}
					{#if !tableau}
						<p class="fa__chapeau">Chargement des acteurs du thème…</p>
					{:else}
						<p class="fa__chapeau">Qui agit sur « {minuscule(themeCourant?.nom ?? '')} »{questionCourante ? `, pour la question « ${minuscule(questionCourante.nom)} »` : ''}, {echelle === 'commune' ? `à ${t.nom}` : `sur le territoire de ${t.nom}`} : les institutions et leur rôle dans le thème, les acteurs clés, ceux qui font sur le terrain. Chaque acteur a sa fiche : son rôle, ses liens, ses sources.</p>
						{#if tableau.cles.length}
							<h3 class="fa__groupe">Acteurs clés <span class="num">{tableau.cles.length}</span></h3>
							<ul class="fa__cles">
								{#each tableau.cles as c (c.id)}<li>{@render carteActeur(c, true)}</li>{/each}
							</ul>
							<p class="legende fa__regle">Retenus par des règles écrites, sans classement : la structure qui exerce la compétence, la collectivité que la loi en charge, les services clés du thème, les établissements de 250 salariés et plus (à défaut, ceux de la tranche la plus haute présente).{tableau.autresExercent ? ` ${pluriel(tableau.autresExercent, 'autre structure exerce', 'autres structures exercent')} une compétence du thème : rangée « Décident ».` : ''}{blasonsVus ? ' Blasons des communes : Wikimedia Commons, auteur et licence de chacun au survol et dans sa fiche ; les autres acteurs gardent la maquette de leur lieu (les logos sont des marques, celui de l’État lui est réservé).' : ''}</p>
						{/if}
						{#each tableau.rangees as r (r.id)}
							{@const liste = ouvertes.has(r.id) ? r.cartes : r.cartes.slice(0, PAR_RANGEE)}
							<section class="fa__rangee" aria-labelledby="fa-rangee-{r.id}">
								<h3 class="fa__groupe" id="fa-rangee-{r.id}">{r.titre} <span class="num">{r.cartes.length}</span></h3>
								<p class="fa__explication">{r.explication}</p>
								{#if liste.length}
									<ul class="fa__cartes">
										{#each liste as c (c.id)}<li>{@render carteActeur(c, false)}</li>{/each}
									</ul>
									{#if r.cartes.length > liste.length}<button type="button" class="lien fa__deplier" onclick={() => (ouvertes = new Set([...ouvertes, r.id]))}>Voir les {pluriel(r.cartes.length - liste.length, 'autre')}</button>{/if}
								{:else if (r.id === 'terrain' || r.id === 'societe') && chargement}
									<p class="legende">Chargement des établissements…</p>
								{:else}
									<p class="legende">{VIDE[r.id] ?? ''}</p>
								{/if}
							</section>
						{/each}
						{#if lignesElus.length}
							<details class="fa__plie">
								<summary>Élus du territoire et qui le représentent</summary>
								<div class="fa__elus">
									{#each lignesElus as v (v.id)}
										<section>
											<h4>{v.titre}</h4>
											<ul>
												{#each v.lignes.slice(0, 12) as l, i (i)}
													<li>
														<span>{l.libelle}</span>
														{#if l.personnes?.length}
															<b>{#each l.personnes as p, k (k)}<span class="fa__elu">{p.nom}{#if p.libelle}<small><i style:background={p.couleur ?? 'transparent'} aria-hidden="true"></i>{p.libelle}{p.nuance ? ` (${p.nuance})` : ''}</small>{/if}</span>{/each}</b>
														{:else}<b>{l.valeur_texte}</b>{/if}
													</li>
												{/each}
											</ul>
											{#if v.lignes.length > 12}<p class="legende">Et {pluriel(v.lignes.length - 12, 'autre ligne')}, dans l’onglet « Thèmes ».</p>{/if}
											{#if v.source}<p class="legende">Source : {v.source}.</p>{/if}
										</section>
									{/each}
								</div>
							</details>
						{/if}
					{/if}

				{:else if vue === 'decide'}
					{@render choixPolitique()}
					<p class="fa__chapeau">Qui exerce chaque compétence pour {lectureEchelle}, qui en délibère, et ce que la loi ou les registres en disent. Les délégations internes (du conseil à l’exécutif, de l’exécutif aux adjoints) ne sont dans aucun registre national.</p>
					<h3 class="fa__groupe">Organigramme de {t.nom}</h3>
					<div class="fa__organi">
						<div class="fa__boite fa__boite--assemblee"><small>Assemblée qui délibère</small><b>{instance}</b>{#if x.liens?.soi?.texte}<span>{x.liens.soi.texte.split(' : ').slice(1).join(' : ') || ''}</span>{/if}</div>
						<div class="fa__trait-v" aria-hidden="true"></div>
						<div class="fa__boite fa__boite--executif">
							<small>Exécutif, élu par l’assemblée</small>
							{#each presidents as [pid, p] (pid)}<b>{p.fonctions.find((f) => f.acteur === focal)?.fonction ?? ''} : {p.nom}</b>{#if p.hatvp}<a href={p.hatvp} rel="external">déclarations (HATVP)</a>{/if}{:else}<b>{echelle === 'commune' ? 'Maire' : 'Président'}</b>{/each}
						</div>
						{#if executif && executif.lignes.length > 1}
							<div class="fa__trait-v" aria-hidden="true"></div>
							<ul class="fa__adjoints">
								{#each executif.lignes.slice(1) as l, i (i)}
									<li><small>{l.libelle}</small><b>{l.personnes?.map((p) => p.nom).join(', ') ?? l.valeur_texte}</b></li>
								{/each}
							</ul>
							<p class="fa__manque">Délégations de fonctions de l’exécutif à ses adjoints ou vice-présidents : pas encore disponibles (arrêtés de délégation non versés).</p>
						{/if}
						<p class="fa__manque">
							Organisation des services :
							{#if organigrammeUrl}<a href={organigrammeUrl} rel="external">organigramme publié par la collectivité</a> (lien de l’annuaire de l’administration, non lu ici).{:else}pas encore disponible (organigramme non versé).{/if}
						</p>
					</div>
					<h3 class="fa__groupe">Qui exerce, qui délibère, politique par politique</h3>
					<div class="fa__tableau-defile">
						<table class="fa__tableau">
							<thead><tr><th scope="col">Politique</th><th scope="col">Qui l’exerce ici</th><th scope="col">Qui délibère</th></tr></thead>
							<tbody>
								{#each x.politiques as p (p.id)}
									{@const ex = exercent(p)}
									<tr class:choisie={p.id === politique}>
										<th scope="row"><button type="button" class="lien" onclick={() => (politique = p.id)}>{p.titre}</button><small>{commun.politiques?.[p.id]?.pivot ?? ''}</small></th>
										<td>
											{#if ex.soi}<span class="fa__puce">{t.nom} elle-même <i title={defs.certitudes?.droit?.libelle}>§</i></span>{/if}
											{#each ex.liste as [id, c] (id)}<button type="button" class="fa__puce" onclick={() => choisirActeur(id)}>{nom(id)} <i title={defs.certitudes?.[c]?.libelle}>{SIGNE_CERTITUDE[c]}</i></button>{/each}
											{#if !ex.soi && !ex.liste.length}<small class="legende">{p.resume}</small>{/if}
										</td>
										<td>{#each deliberent(p).slice(0, 3) as e, i (i)}<small class="fa__delib">{e.texte}</small>{:else}<small class="legende">Pas encore disponible pour cette politique : l’assemblée de chaque structure est dans sa fiche (cliquer son nom).</small>{/each}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
					<h3 class="fa__groupe">Le détail pour « {minuscule(titrePol(politique))} »</h3>
					{#key politique}<ChaineActeurs {x} {commun} {lien} montrer={(p) => { montrer(p); if (p) fermer(); }} seules={[politique]} />{/key}

				{:else if vue === 'liens'}
					<div class="fa__barre">
						<div class="fa__profondeurs" role="group" aria-label="Façon de lire les liens">
							{#each [['organigramme', 'Organigramme'], ['liste', 'Liste des liens'], ['chemin', 'Chemin jusqu’à un acteur']] as [m, l] (m)}
								<button type="button" aria-pressed={modeLiens === m} onclick={() => (modeLiens = m)}>{l}</button>
							{/each}
						</div>
					</div>
					{#if modeLiens === 'organigramme'}
						<p class="fa__chapeau">Les acteurs du thème rangés de l’État au terrain, et ce que les sources disent de leurs liens avec {t.nom}. Chaque trait porte un mot et un signe de certitude ; survoler ou choisir un acteur montre tous ses liens.</p>
						{#if famillesOrg.length}
							<p class="fa__signes legende">
								{#each famillesOrg as f (f)}
									{@const st = styleDe(f)}
									<span><svg width="30" height="10" aria-hidden="true">{#if st.double}<line x1="1" y1="5" x2="29" y2="5" class="fa__ligne" stroke-width="4" /><line x1="1" y1="5" x2="29" y2="5" class="fa__ligne-vide" stroke-width="1.6" />{:else}<line x1="1" y1="5" x2="29" y2="5" class="fa__ligne" stroke-width={st.w} stroke-dasharray={st.dash} stroke-linecap="round" />{/if}</svg> {defs.familles?.[f]?.libelle ?? f}</span>
								{/each}
								{#each ORDRE_CERTITUDE as c (c)}<span><i>{SIGNE_CERTITUDE[c]}</i> {defs.certitudes?.[c]?.libelle}</span>{/each}
							</p>
						{/if}
						{#if !organigramme}
							<p class="legende">Chargement des acteurs du thème…</p>
						{:else}
							<div class="fa__org" class:etroit bind:this={orgEl} bind:clientWidth={largeurOrg}>
								<svg class="fa__org-traits" width={tailleOrg.w} height={tailleOrg.h} aria-hidden="true">
									<defs>
										<marker id="fa-pointe" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
											<path d="M0 0 L10 5 L0 10 z" class="fa__pointe" />
										</marker>
									</defs>
									{#each traitsOrg as tr (tr.cle)}
										{@const st = styleDe(tr.famille)}
										<g class="fa__trait" class:eteint={!tr.fort} class:faible={tr.certitude === 'deduit' || tr.certitude === 'incertain'}>
											{#if st.double}
												<path d={tr.d} class="fa__ligne" stroke-width="4" />
												<path d={tr.d} class="fa__ligne-vide" stroke-width="1.6" marker-end={tr.fin ? 'url(#fa-pointe)' : null} marker-start={tr.fin ? null : 'url(#fa-pointe)'} />
											{:else}
												<path d={tr.d} class="fa__ligne" stroke-width={st.w} stroke-dasharray={st.dash} stroke-linecap="round" marker-end={tr.fin ? 'url(#fa-pointe)' : null} marker-start={tr.fin ? null : 'url(#fa-pointe)'} />
											{/if}
										</g>
									{/each}
								</svg>
								{#each organigramme as b (b.id)}
									<section class="fa__bande" aria-label={b.titre}>
										<h4>{b.titre}</h4>
										<div class="fa__bande-cartes">
											{#each b.cartes as c (c.id)}
												{@const mots = etroit ? liensSoi(c.id) : []}
												<button
													type="button"
													class="fa__noeud"
													class:soi={c.soi}
													class:cle={c.cle}
													class:eteint={actif && actif !== c.id && !(tableau?.traits ?? []).some((tr) => (tr.de === actif && tr.vers === c.id) || (tr.vers === actif && tr.de === c.id))}
													data-noeud={c.id}
													aria-pressed={selection?.acteur === c.id}
													onclick={() => choisirActeur(c.id)}
													onpointerenter={() => (survol = c.id)}
													onpointerleave={() => (survol = null)}
													onfocus={() => (survol = c.id)}
													onblur={() => (survol = null)}
												>
													{@render avatar(c, 32)}
													<span class="fa__noeud-texte">
														<b>{c.nom}</b>
														<small>{c.soi ? 'Le territoire lu' : (c.cle ?? c.nature ?? c.roles[0]?.texte ?? '')}</small>
														{#each mots as m, i (i)}<small class="fa__mot-etroit">{m}</small>{/each}
													</span>
													{#if c.personnes.length}{@render pastille(c.personnes[0])}{/if}
												</button>
											{/each}
											{#if b.reste}<button type="button" class="fa__plus" onclick={() => (bandesOuvertes = new Set([...bandesOuvertes, b.id]))}>Et {pluriel(b.reste, 'autre')}</button>{/if}
										</div>
									</section>
								{/each}
								<svg class="fa__org-mots" width={tailleOrg.w} height={tailleOrg.h} aria-hidden="true">
									{#each traitsOrg.filter((tr) => tr.fort) as tr (tr.cle)}
										<text x={tr.lx} y={tr.ly} text-anchor="middle" class="fa__mot">{tr.mots} {SIGNE_CERTITUDE[tr.certitude] ?? ''}</text>
									{/each}
								</svg>
							</div>
							<p class="legende">Le comptable public et la chambre régionale des comptes contrôlent tous les actes : ils sont dans la bande de l’État, sans trait. Un acteur sans trait est rattaché au thème par sa mission (annuaire de l’administration), son activité (répertoire SIRENE) ou sa déclaration (HATVP), pas par une relation publiée.</p>
						{/if}
					{:else if modeLiens === 'liste'}
						<p class="fa__chapeau">Chaque lien de l’organigramme, avec ses politiques, sa certitude et sa source.</p>
						<div class="fa__tableau-defile">
							<table class="fa__tableau">
								<thead><tr><th scope="col">Lien</th><th scope="col">Politiques</th><th scope="col">Certitude</th><th scope="col">Source</th></tr></thead>
								<tbody>
									{#each (tableau?.traits ?? []).flatMap((tr) => tr.relations) as r, i (i)}
										<tr>
											<td>{libelleRelation(r)}</td>
											<td>{r.politiques.map((p) => titrePol(p)).join(', ') || 'toutes'}</td>
											<td><i>{SIGNE_CERTITUDE[r.certitude]}</i> {defs.certitudes?.[r.certitude]?.libelle}</td>
											<td>{r.source === 'droit' ? r.fondement : (sourceDe(r.source)?.nom ?? r.source)}</td>
										</tr>
									{:else}
										<tr><td colspan="4">Aucun lien publié entre les acteurs de ce thème.</td></tr>
									{/each}
								</tbody>
							</table>
						</div>
					{:else}
						{@render choixPolitique()}
						<p class="fa__chapeau">{defs.profondeurs?.chemin?.explication}</p>
						<div class="fa__familles" role="group" aria-label="Familles de relations">
							{#each FAMILLES as f (f)}
								{@const st = styleDe(f)}
								<button type="button" aria-pressed={familles.has(f)} disabled={!comptesFamilles[f]} title={defs.familles?.[f]?.question} onclick={() => basculerFamille(f)}>
									<svg width="30" height="10" aria-hidden="true">
										{#if st.double}<line x1="1" y1="5" x2="29" y2="5" class="fa__ligne" stroke-width="4" /><line x1="1" y1="5" x2="29" y2="5" class="fa__ligne-vide" stroke-width="1.6" />
										{:else}<line x1="1" y1="5" x2="29" y2="5" class="fa__ligne" class:fin={f === 'terrain'} stroke-width={st.w} stroke-dasharray={st.dash} stroke-linecap="round" />{/if}
									</svg>
									{defs.familles?.[f]?.libelle ?? f} <span class="num">{comptesFamilles[f] ?? 0}</span>
								</button>
							{/each}
						</div>
						<label class="fa__cible">
							<span>Chemin de {t.nom} à</span>
							<select bind:value={cible}>
								<option value={null}>choisir un acteur…</option>
								{#each GROUPES_ACTEURS as [g, titre] (g)}
									{@const ids = cibles.filter((id) => groupeDe(id) === g)}
									{#if ids.length}<optgroup label={titre}>{#each ids as id (id)}<option value={id}>{nom(id)}</option>{/each}</optgroup>{/if}
								{/each}
							</select>
						</label>
						{#if cible && etapesChemin.length}
							<ol class="fa__chemin">
								{#each etapesChemin as e, i (i)}
									{#if e.r}
										<li class="fa__maillon">
											<span class="fa__fleche" aria-hidden="true">↓</span>
											<span>
												<b>{nom(e.r.de)}</b> {types[e.r.type]?.libelle} <b>{nom(e.r.vers)}</b>
												{#if e.r.politiques.length}<small>({e.r.politiques.map((p) => minuscule(titrePol(p))).join(', ')})</small>{/if}
												<small class="fa__preuve">
													<i>{SIGNE_CERTITUDE[e.r.certitude]}</i> {defs.certitudes?.[e.r.certitude]?.libelle}
													· {#if e.r.source === 'droit'}{e.r.fondement ?? 'loi'}{:else}{sourceDe(e.r.source)?.nom ?? e.r.source}{#if sourceDe(e.r.source)?.acquis_le}, acquise le {date(sourceDe(e.r.source).acquis_le)}{/if}{/if}
												</small>
											</span>
										</li>
									{/if}
									<li class="fa__etape-acteur">
										<button type="button" class="fa__carte" aria-pressed={selection?.acteur === e.id} onclick={() => choisirActeur(e.id)}>
											<b>{nom(e.id)}</b>{#if acteur(e.id)?.nature}<small>{acteur(e.id).nature}</small>{/if}
										</button>
									</li>
								{/each}
							</ol>
						{:else if cible}
							<p class="legende">Aucun chemin avec les familles de relations retenues : en cocher d’autres.</p>
						{:else}
							<p class="legende">Choisir un acteur : la fenêtre montre par quels maillons il est relié à {t.nom}, chacun avec sa source. On y vient aussi depuis la fiche d’un acteur.</p>
						{/if}
					{/if}

				{:else if vue === 'circuit'}
					{#if !circuits.length}
						<p class="fa__chapeau">Pas encore disponible pour {lectureEchelle} : les articles propres au département ne sont pas encore saisis dans le registre des circuits.</p>
					{:else}
						{@render choixPolitique()}
						<p class="fa__chapeau">La suite des actes qu’une décision exige, qui les prend et ce qui peut l’arrêter, d’après la loi. Ce qui s’est réellement passé ici (délibérations, arrêtés) n’est pas chargé.</p>
						<div class="fa__circuits" role="group" aria-label="Circuits de décision">
							{#each circuitsTries as c (c.id)}
								<button type="button" aria-pressed={circuit?.id === c.id} onclick={() => (circuitId = c.id)}>
									{c.def.titre}{#if c.def.politiques?.includes(politique)}<small>&nbsp;· pour cette politique</small>{/if}
								</button>
							{/each}
						</div>
						{#if circuit}
							{#if polCircuit}<p class="legende">Politique : {minuscule(titrePol(polCircuit))}.</p>{/if}
							<ol class="fa__etapes">
								{#each circuit.def.etapes as e, i (i)}
									{@const q = quiEtape(e)}
									{@const s = seuilIci(e.seuil)}
									<li class="fa__etape fa__etape--{e.nature}">
										<span class="fa__nature">{defs.natures?.[e.nature] ?? e.nature}</span>
										<div>
											<p class="fa__qui">
												{#if q.ids.length === 1 && !q.ids[0].startsWith('p:')}<button type="button" class="lien" onclick={() => choisirActeur(q.ids[0])}>{q.texte}</button>{:else}{q.texte}{/if}
											</p>
											<p>{e.fait}</p>
											{#if e.delai}<p class="fa__delai">Délai : {e.delai}.</p>{/if}
											{#if s}{#each s.textes as tx, j (j)}<p class="fa__seuil">{tx}</p>{/each}{#if s.note}<p class="legende">{s.note}</p>{/if}{/if}
											{#if e.bloque}<p class="fa__bloque"><b>Peut bloquer :</b> {e.bloque}</p>{/if}
											{#if e.note}<p class="legende">{e.note}</p>{/if}
											{#if q.note}<p class="legende">{q.note}</p>{/if}
											<p class="fa__fondement"><Provenance famille="droit" familles={commun.familles} /> {e.fondement}</p>
										</div>
									</li>
								{/each}
							</ol>
							<p class="legende">Circuit proposé par le prototype d’après les articles cités, à faire relire par un juriste ; à valider par T.</p>
						{/if}
					{/if}

				{:else}
					{@render choixPolitique()}
					<p class="fa__chapeau">D’où vient chaque relation montrée pour « {minuscule(titrePol(politique))} », de quand date la source, et ce qu’il faudrait verser pour établir ce que les registres nationaux ne publient pas.</p>
					<h3 class="fa__groupe">Degré de certitude des {pluriel(toutes.length, 'relation')}</h3>
					<ul class="fa__certitude-liste">
						{#each ORDRE_CERTITUDE as c (c)}
							<li><i>{SIGNE_CERTITUDE[c]}</i><b>{defs.certitudes?.[c]?.libelle}</b><span class="num">{resumeIci.certitudes[c] ?? 0}</span><small>{defs.certitudes?.[c]?.explication}</small></li>
						{/each}
					</ul>
					<h3 class="fa__groupe">Sources</h3>
					<div class="fa__tableau-defile">
						<table class="fa__tableau">
							<thead><tr><th scope="col">Source</th><th scope="col">Producteur</th><th scope="col">Acquise le</th><th scope="col">Licence</th><th scope="col">Relations</th></tr></thead>
							<tbody>
								{#each sourcesUtilisees as [s, n] (s)}
									{@const src = sourceDe(s)}
									<tr>
										<td><Provenance famille={familleSource(s)} familles={commun.familles} /> {src?.nom ?? s} <small class="num">{s}</small></td>
										<td>{src?.producteur ?? ''}</td>
										<td class="num">{date(src?.acquis_le)}</td>
										<td>{src?.licence ?? ''}</td>
										<td class="num">{n}</td>
									</tr>
								{/each}
							</tbody>
						</table>
					</div>
					<h3 class="fa__groupe">Articles de loi cités</h3>
					<ul class="fa__fondements">
						{#each fondements as [f, n] (f)}<li><Provenance famille="droit" familles={commun.familles} /> {f} <small class="num">{pluriel(n, 'relation')}</small></li>{/each}
					</ul>
					<h3 class="fa__groupe">Ce qui manque, et où le trouver</h3>
					<ul class="fa__manques">
						{#each defs.manques ?? [] as m, i (i)}
							{@const pieces = m.pieces.map((p, j) => {
								const titre = commun.types_documents?.[p]?.titre ?? p;
								return j && !/^.[A-Z]/.test(titre) ? titre.charAt(0).toLowerCase() + titre.slice(1) : titre;
							})}
							{@const ou = [...new Set(m.pieces.map((p) => commun.types_documents?.[p]?.ou).filter(Boolean))]}
							<li>
								<b>{m.texte}</b>
								<small>Pas encore disponible : {pieces.join(', ')} à verser.{ou.length ? ` Où les trouver : ${ou.join(' ; ')}.` : ''}</small>
							</li>
						{/each}
					</ul>
					<p class="legende">Une relation qu’aucune source ne montre n’est pas tracée. La date est celle de la dernière acquisition de la source par le prototype, pas celle de sa mise à jour par le producteur.</p>
				{/if}
			</section>

			{#if selection?.acteur}
				{@const a = acteur(selection.acteur)}
				{@const ca = carteDe(selection.acteur)}
				<aside class="fa__fiche" aria-label="Fiche de l’acteur choisi">
					<button type="button" class="fa__fermer fa__fermer--fiche" aria-label="Fermer la fiche" onclick={() => (selection = null)}>×</button>
					<div class="fa__fiche-tete">
						{#if ca}{@render avatar(ca, 46)}{/if}
						<div>
							<p class="surtitre">{ca?.rangee ? (tableau?.rangees.find((r) => r.id === ca.rangee)?.titre ?? '') : (GROUPES_ACTEURS.find(([g]) => g === groupeDe(selection.acteur))?.[1] ?? '')}</p>
							<h3 class="serif">{a?.nom ?? ca?.nom ?? selection.acteur}</h3>
						</div>
					</div>
					{#if a?.nature ?? ca?.nature}<p class="legende">{a?.nature ?? ca?.nature}</p>{/if}
					{#if ca?.blason}<p class="legende fa__credit">Blason : {ca.blason.auteur}, <a href={ca.blason.page} rel="external noopener">{ca.blason.licence}</a> (Wikimedia Commons)</p>{/if}
					{#if ca?.cle}<p class="fa__pourquoi">Acteur clé : {minuscule(ca.cle)}</p>{/if}
					{#if ca?.roles.length}
						<h4>Rôle dans le thème</h4>
						<ul class="fa__relations">
							{#each ca.roles as r, i (i)}
								<li>
									<span>{r.texte}</span>
									<small class="fa__preuve">
										<i>{SIGNE_CERTITUDE[r.certitude] ?? ''}</i> {defs.certitudes?.[r.certitude]?.libelle ?? ''}
										· {#if r.source === 'droit'}<Provenance famille="droit" familles={commun.familles} /> {r.fondement ?? 'loi'}{:else}<Provenance famille={familleSource(r.source)} familles={commun.familles} /> {sourceDe(r.source)?.producteur ?? r.source}{/if}{r.politiques.length ? ` · ${r.politiques.map((p) => minuscule(titrePol(p))).join(', ')}` : ''}
									</small>
								</li>
							{/each}
						</ul>
					{/if}
					{#if ca?.lieu}<p class="legende">{ca.ici ? 'Sur le territoire, à' : 'Compétent ici, installé à'} {ca.lieu}.</p>{/if}
					{#if ca?.membres?.length}
						<h4>Les {ca.membres.length} lieux</h4>
						<ul class="fa__liste">
							{#each ca.membres as id (id)}{@const m = carteDe(id)}<li><button type="button" class="lien" onclick={() => choisirActeur(id)}>{m?.nom ?? id}</button>{m?.lieu ? ` · ${m.lieu}` : ''}</li>{/each}
						</ul>
					{/if}
					{#if ca?.personnes.length}
						<h4>Qui la préside</h4>
						<ul class="fa__liste">
							{#each ca.personnes as pe (pe.id)}<li class="fa__personne">{@render pastille(pe)}<span>{pe.fonction} : <b>{pe.nom}</b>{pe.nuance ? ` (${pe.nuance})` : ''}{#if pe.hatvp} · <a href={pe.hatvp} rel="external">déclarations HATVP</a>{/if}</span></li>{/each}
						</ul>
					{/if}
					{#if ca?.activites?.length}
						<h4>Activités déclarées à la HATVP (extraits)</h4>
						<ul class="fa__liste">{#each ca.activites as ac, i (i)}<li><span class="num">{date(ac.date)}</span> {ac.objet}</li>{/each}</ul>
					{/if}
					{#if ca && (ca.id.startsWith('e:') || ca.id.startsWith('m:'))}<p class="fa__contact"><a href="https://annuaire-entreprises.data.gouv.fr/etablissement/{ca.id.slice(2)}" rel="external">Fiche de l’établissement (annuaire des entreprises)</a></p>{/if}
					{#if a?.aom}<p class="legende">Autorité organisatrice nommée par la fiche du jeu : {a.aom}.</p>{/if}
					<div class="fa__actions">
						{#if selection.acteur !== focal && a && cibles.includes(selection.acteur)}<button type="button" class="at-btn at-btn--secondaire" onclick={() => voirChemin(selection.acteur)}>Chemin depuis {t.nom}</button>{/if}
						{#if a?.page}<a class="at-btn at-btn--discret" href={lien(a.page.type, a.page.slug)}>Sa page</a>{/if}
						{#if a && !a.tout && a.communes?.length}<button type="button" class="at-btn at-btn--discret" onclick={() => { montrer({ id: a.id, nom: a.nom, codes: a.communes }); fermer(); }}>Voir sur la carte</button>{/if}
					</div>
					{#if a?.contact}
						<p class="fa__contact">
							{#if a.contact.site}<a href={a.contact.site} rel="external">site</a>{/if}
							{#if a.contact.fiche}<a href={a.contact.fiche} rel="external">annuaire de l’administration</a>{/if}
							{#if a.contact.organigramme}<a href={a.contact.organigramme} rel="external">organigramme</a>{/if}
							{#if a.contact.entreprise}<a href={a.contact.entreprise} rel="external">annuaire des entreprises</a>{/if}
							{#if a.contact.telephone}<span class="num">{a.contact.telephone}</span>{/if}
						</p>
					{/if}
					{#if a?.personne}
						<ul class="fa__liste">{#each a.personne.fonctions as f, i (i)}<li>{f.fonction} · {nom(f.acteur)}</li>{/each}</ul>
						{#if a.hatvp}<p><a href={a.hatvp} rel="external">Déclarations publiées par la HATVP</a></p>{/if}
					{/if}
					{#each relationsDe(selection.acteur) as [f, rs] (f)}
						<h4>{defs.familles?.[f]?.libelle ?? f}</h4>
						<ul class="fa__relations">
							{#each rs as r, i (i)}
								<li>
									<span>{libelleRelation(r)}{r.politiques.length ? ` (${r.politiques.map((p) => minuscule(titrePol(p))).join(', ')})` : ''}.</span>
									{#if r.texte}<small>{r.texte}</small>{/if}
									<small class="fa__preuve">
										<i>{SIGNE_CERTITUDE[r.certitude]}</i> {defs.certitudes?.[r.certitude]?.libelle} ·
										{#if r.source === 'droit'}<Provenance famille="droit" familles={commun.familles} /> {r.fondement ?? ''}{:else}<Provenance famille={familleSource(r.source)} familles={commun.familles} /> {sourceDe(r.source)?.producteur ?? r.source}{#if sourceDe(r.source)?.acquis_le}, acquise le {date(sourceDe(r.source).acquis_le)}{/if}{/if}
									</small>
								</li>
							{/each}
						</ul>
					{:else}
						{#if !ca}<p class="legende">Aucune relation pour cette politique avec les familles retenues.</p>{/if}
					{/each}
				</aside>
			{/if}
		</div>
	</div>
</div>

<style>
	.fa {
		position: fixed;
		inset: 0;
		z-index: 60;
		background: rgb(20 24 30 / 0.34);
		display: grid;
		place-items: center;
		padding: 18px;
	}
	.fa__fenetre {
		width: min(1320px, 100%);
		height: min(880px, 100%);
		background: var(--surface);
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-l);
		box-shadow: 0 18px 60px rgb(0 0 0 / 0.22);
		display: grid;
		grid-template-columns: 236px minmax(0, 1fr);
		grid-template-rows: auto minmax(0, 1fr);
		overflow: hidden;
		font-family: var(--font-sans);
		color: var(--encre);
	}
	.fa__tete {
		grid-column: 1 / -1;
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 18px;
		padding: 12px 16px 10px 20px;
		border-bottom: 1px solid var(--filet);
	}
	.fa__tete > div:first-child {
		flex: 1;
		min-width: 0;
	}
	.fa__tete h2 {
		margin: 0;
		font-size: 1.45rem;
		line-height: 1.1;
		outline: none;
	}
	.fa__tete .surtitre {
		margin: 0 0 2px;
	}
	.fa__politique {
		display: grid;
		gap: 2px;
		font-size: 0.75rem;
		color: var(--encre-3);
	}
	.fa__politique select,
	.fa__cible select {
		font: inherit;
		font-size: 0.875rem;
		color: var(--encre);
		padding: 5px 8px;
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-s);
		background: var(--surface);
		max-width: 320px;
	}
	.fa__fermer {
		border: 0;
		background: none;
		font-size: 1.6rem;
		line-height: 1;
		color: var(--encre-2);
		cursor: pointer;
		padding: 4px 8px;
		border-radius: var(--rayon-s);
	}
	.fa__fermer:hover,
	.fa__fermer:focus-visible {
		background: var(--surface-sourde);
	}
	.fa__questions {
		border-right: 1px solid var(--filet);
		padding: 10px 8px;
		overflow: auto;
		display: grid;
		align-content: start;
		gap: 4px;
		background: var(--surface-sourde);
	}
	.fa__questions button {
		display: grid;
		grid-template-columns: 24px 1fr;
		gap: 8px;
		text-align: left;
		border: 1px solid transparent;
		background: none;
		padding: 9px 8px;
		border-radius: var(--rayon-m);
		cursor: pointer;
		font: inherit;
		color: var(--encre);
	}
	.fa__questions button:hover {
		background: var(--surface);
	}
	.fa__questions button[aria-current='page'] {
		background: var(--surface);
		border-color: var(--filet-fort);
	}
	.fa__questions b {
		display: block;
		font-size: 0.875rem;
		line-height: 1.25;
	}
	.fa__questions small {
		display: -webkit-box;
		-webkit-line-clamp: 4;
		line-clamp: 4;
		-webkit-box-orient: vertical;
		overflow: hidden;
		font-size: 0.75rem;
		color: var(--encre-3);
		line-height: 1.3;
		margin-top: 2px;
	}
	.fa__num {
		width: 22px;
		height: 22px;
		border-radius: 50%;
		border: 1px solid var(--encre-3);
		display: grid;
		place-items: center;
		font-size: 0.75rem;
		color: var(--encre-2);
	}
	button[aria-current='page'] .fa__num {
		background: var(--encre);
		border-color: var(--encre);
		color: var(--surface);
	}
	.fa__corps {
		display: grid;
		grid-template-columns: minmax(0, 1fr);
		min-height: 0;
		position: relative;
	}
	.fa__corps.avec-fiche {
		grid-template-columns: minmax(0, 1fr) 330px;
	}
	.fa__contenu {
		overflow: auto;
		padding: 14px 22px 28px;
		min-height: 0;
	}
	.fa__chapeau {
		margin: 0 0 12px;
		color: var(--encre-2);
		font-size: 0.9rem;
		max-width: 78ch;
	}
	.fa__groupe {
		font-size: 0.8125rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--encre-2);
		margin: 18px 0 8px;
		font-weight: 600;
	}
	.fa__groupe .num {
		color: var(--encre-3);
		font-weight: 400;
		margin-left: 4px;
	}
	.fa__cartes {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(230px, 1fr));
		gap: 8px;
	}
	.fa__carte {
		width: 100%;
		text-align: left;
		display: grid;
		gap: 3px;
		padding: 9px 10px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--surface);
		font: inherit;
		color: var(--encre);
		cursor: pointer;
		position: relative;
	}
	.fa__carte:hover {
		border-color: var(--filet-fort);
	}
	.fa__carte[aria-pressed='true'] {
		border-color: var(--action);
		box-shadow: inset 0 0 0 1px var(--action);
	}
	.fa__carte b {
		font-size: 0.875rem;
		line-height: 1.25;
		padding-right: 28px;
	}
	.fa__carte small {
		color: var(--encre-3);
		font-size: 0.75rem;
	}
	.fa__signes i,
	.fa__preuve i,
	.fa__puce i,
	.fa__certitude-liste i {
		font-style: normal;
	}
	.fa__elus {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
		gap: 10px 18px;
	}
	.fa__elus h4,
	.fa__fiche h4 {
		margin: 6px 0 4px;
		font-size: 0.8125rem;
	}
	.fa__elus ul,
	.fa__liste,
	.fa__relations,
	.fa__fondements,
	.fa__manques,
	.fa__certitude-liste {
		list-style: none;
		margin: 0;
		padding: 0;
	}
	.fa__elus li {
		font-size: 0.8125rem;
		padding: 2px 0;
		display: flex;
		gap: 6px;
		justify-content: space-between;
		border-bottom: 1px solid var(--filet);
	}
	.fa__elus li span {
		color: var(--encre-3);
	}
	.fa__elus li b {
		font-weight: 500;
		text-align: right;
	}
	.fa__elu {
		display: block;
	}
	.fa__elu small {
		display: flex;
		justify-content: flex-end;
		align-items: center;
		gap: 5px;
		font-weight: 400;
		font-size: 0.6875rem;
		color: var(--encre-3);
	}
	.fa__elu i {
		width: 8px;
		height: 8px;
		border-radius: 2px;
		box-shadow: inset 0 0 0 1px rgb(20 33 61 / 0.18);
	}
	/* Organigramme */
	.fa__organi {
		display: grid;
		justify-items: center;
		gap: 0;
		padding: 6px 0 2px;
	}
	.fa__boite {
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-m);
		padding: 8px 16px;
		text-align: center;
		display: grid;
		gap: 2px;
		min-width: 260px;
		background: var(--surface);
	}
	.fa__boite small {
		color: var(--encre-3);
		font-size: 0.6875rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
	}
	.fa__boite span,
	.fa__boite a {
		font-size: 0.75rem;
		color: var(--encre-2);
	}
	.fa__boite--executif {
		background: var(--surface-sourde);
	}
	.fa__trait-v {
		width: 1px;
		height: 16px;
		background: var(--encre-3);
	}
	.fa__adjoints {
		list-style: none;
		margin: 0;
		padding: 8px 0 0;
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 6px;
		border-top: 1px solid var(--encre-3);
		max-width: 100%;
	}
	.fa__adjoints li {
		border: 1px solid var(--filet);
		border-radius: var(--rayon-s);
		padding: 4px 8px;
		display: grid;
		font-size: 0.75rem;
		text-align: center;
	}
	.fa__adjoints small {
		color: var(--encre-3);
	}
	.fa__manque {
		font-size: 0.75rem;
		color: var(--encre-3);
		border: 1px dashed var(--filet-fort);
		border-radius: var(--rayon-s);
		padding: 4px 10px;
		margin: 8px 0 0;
		text-align: center;
		max-width: 70ch;
	}
	.fa__tableau-defile {
		overflow-x: auto;
	}
	.fa__tableau {
		border-collapse: collapse;
		width: 100%;
		font-size: 0.8125rem;
	}
	.fa__tableau th,
	.fa__tableau td {
		text-align: left;
		vertical-align: top;
		padding: 6px 8px;
		border-bottom: 1px solid var(--filet);
	}
	.fa__tableau thead th {
		font-size: 0.6875rem;
		text-transform: uppercase;
		letter-spacing: 0.04em;
		color: var(--encre-3);
		font-weight: 600;
	}
	.fa__tableau tbody th {
		font-weight: 500;
		min-width: 170px;
	}
	.fa__tableau tbody th small {
		display: block;
		color: var(--encre-3);
		font-weight: 400;
		font-size: 0.6875rem;
	}
	.fa__tableau tr.choisie {
		background: var(--action-fond);
	}
	.fa__puce {
		display: inline-flex;
		gap: 4px;
		align-items: baseline;
		font: inherit;
		font-size: 0.75rem;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-pilule);
		padding: 1px 8px;
		margin: 0 4px 4px 0;
		background: var(--surface);
		color: var(--encre);
		cursor: pointer;
	}
	span.fa__puce {
		cursor: default;
	}
	.fa__delib {
		display: block;
		color: var(--encre-2);
		font-size: 0.75rem;
	}
	/* Carte des liens */
	.fa__barre {
		display: flex;
		align-items: center;
		justify-content: space-between;
		gap: 12px;
		flex-wrap: wrap;
		margin-bottom: 8px;
	}
	.fa__profondeurs,
	.fa__circuits {
		display: inline-flex;
		flex-wrap: wrap;
		gap: 0;
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-m);
		overflow: hidden;
	}
	.fa__profondeurs button,
	.fa__circuits button {
		font: inherit;
		font-size: 0.8125rem;
		border: 0;
		border-right: 1px solid var(--filet);
		background: var(--surface);
		color: var(--encre);
		padding: 6px 12px;
		cursor: pointer;
	}
	.fa__profondeurs button:last-child,
	.fa__circuits button:last-child {
		border-right: 0;
	}
	.fa__profondeurs button[aria-pressed='true'],
	.fa__circuits button[aria-pressed='true'] {
		background: var(--encre);
		color: var(--surface);
	}
	.fa__circuits {
		margin-bottom: 10px;
	}
	.fa__circuits small {
		opacity: 0.8;
	}
	.fa__familles {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 4px 0 6px;
	}
	.fa__familles button {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		font: inherit;
		font-size: 0.75rem;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-pilule);
		background: var(--surface);
		color: var(--encre-2);
		padding: 3px 10px 3px 6px;
		cursor: pointer;
	}
	.fa__familles button[aria-pressed='false'] {
		opacity: 0.5;
		text-decoration: line-through;
	}
	.fa__familles button:disabled {
		opacity: 0.3;
		cursor: default;
	}
	.fa__familles .num {
		color: var(--encre-3);
	}
	.fa__signes {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 14px;
		margin: 0 0 8px;
	}
	.fa__ligne {
		fill: none;
		stroke: var(--encre-2);
	}
	.fa__ligne.fin {
		stroke: var(--encre-3);
	}
	.fa__ligne-vide {
		fill: none;
		stroke: var(--papier, var(--surface));
	}
	.fa__familles .fa__ligne-vide {
		stroke: var(--surface);
	}
	.fa__pointe {
		fill: var(--encre-2);
	}
	.fa__trait {
		transition: opacity 0.12s;
	}
	.fa__trait.faible .fa__ligne {
		stroke: var(--encre-3);
	}
	.fa__trait.eteint {
		opacity: 0.12;
	}
	/* Qui intervient : acteurs clés, rangées, cartes avec vignette */
	.fa__sous-themes {
		flex-basis: 100%;
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin-top: 2px;
	}
	.fa__sous-themes button {
		font: inherit;
		font-size: 0.8125rem;
		padding: 4px 11px;
		border-radius: var(--rayon-pilule);
		border: 1px solid var(--filet-fort);
		background: var(--surface);
		color: var(--encre-2);
		cursor: pointer;
	}
	.fa__sous-themes button[aria-pressed='true'] {
		background: var(--encre);
		border-color: var(--encre);
		color: var(--surface);
	}
	.fa__politique--ligne {
		display: flex;
		align-items: center;
		gap: 8px;
		margin: 0 0 10px;
		font-size: 0.8125rem;
	}
	.fa__cles {
		list-style: none;
		margin: 0;
		padding: 0;
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
		gap: 8px;
	}
	.fa__regle {
		margin: 6px 0 4px;
		max-width: 90ch;
	}
	.fa__rangee {
		margin-top: 6px;
	}
	.fa__rangee .fa__groupe {
		margin-bottom: 2px;
	}
	.fa__explication {
		margin: 0 0 8px;
		font-size: 0.8125rem;
		color: var(--encre-3);
		max-width: 90ch;
	}
	.fa__deplier {
		margin-top: 6px;
		font-size: 0.8125rem;
	}
	.fa__acteur {
		width: 100%;
		height: 100%;
		text-align: left;
		display: grid;
		grid-template-columns: auto minmax(0, 1fr) auto;
		align-items: start;
		gap: 10px;
		padding: 9px 10px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--surface);
		font: inherit;
		color: var(--encre);
		cursor: pointer;
	}
	.fa__acteur:hover {
		border-color: var(--filet-fort);
	}
	.fa__acteur[aria-pressed='true'] {
		border-color: var(--action);
		box-shadow: inset 0 0 0 1px var(--action);
	}
	.fa__acteur.grande {
		padding: 11px 12px;
		background: var(--surface-sourde);
	}
	.fa__acteur.grande.cle {
		border-color: var(--filet-fort);
	}
	.fa__vignette {
		display: grid;
		place-items: center;
		border-radius: var(--rayon-m);
		background: var(--surface-sourde);
		padding: 2px;
	}
	.grande .fa__vignette {
		background: var(--surface);
	}
	.fa__acteur-texte {
		display: grid;
		gap: 2px;
		min-width: 0;
	}
	.fa__acteur-texte b {
		font-size: 0.875rem;
		line-height: 1.25;
	}
	.fa__role {
		font-size: 0.78rem;
		line-height: 1.35;
		color: var(--encre-2);
		display: -webkit-box;
		-webkit-line-clamp: 3;
		line-clamp: 3;
		-webkit-box-orient: vertical;
		overflow: hidden;
	}
	.fa__meta {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 2px 6px;
		font-size: 0.7rem;
		color: var(--encre-3);
	}
	.fa__meta i {
		font-style: normal;
		color: var(--encre-2);
	}
	.fa__badge {
		font-size: 0.65rem;
		text-transform: uppercase;
		letter-spacing: 0.05em;
		padding: 0 5px;
		border-radius: var(--rayon-pilule);
		border: 1px solid var(--encre-3);
		color: var(--encre-2);
	}
	.fa__pourquoi {
		font-style: normal;
		font-size: 0.75rem;
		font-weight: 600;
		color: var(--action);
		margin: 0;
	}
	.fa__preside {
		display: flex;
		align-items: center;
		gap: 6px;
		font-size: 0.72rem;
		color: var(--encre-2);
		margin-top: 2px;
	}
	.fa__personnes {
		display: flex;
		gap: 2px;
	}
	.fa__initiales {
		flex: none;
		width: 24px;
		height: 24px;
		border-radius: 50%;
		display: inline-grid;
		place-items: center;
		font-size: 0.62rem;
		font-weight: 700;
		letter-spacing: 0.02em;
		background: var(--surface);
		color: var(--encre);
		box-shadow: inset 0 0 0 1.5px var(--filet-fort);
	}
	.fa__initiales.nuancee {
		box-shadow: inset 0 0 0 2.5px var(--anneau);
	}
	.fa__blason {
		object-fit: contain;
		flex: none;
	}
	.fa__credit a {
		color: inherit;
	}
	.fa__avatar-vide {
		display: inline-block;
		border-radius: var(--rayon-s);
		background: var(--surface-sourde);
	}
	.fa__plie {
		margin-top: 18px;
		border-top: 1px solid var(--filet);
		padding-top: 8px;
	}
	.fa__plie summary {
		cursor: pointer;
		font-size: 0.8125rem;
		font-weight: 600;
		color: var(--encre-2);
		text-transform: uppercase;
		letter-spacing: 0.04em;
	}
	/* Organigramme par échelon */
	.fa__org {
		position: relative;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-m);
		background: var(--papier, var(--surface));
		overflow: hidden;
	}
	.fa__org-traits,
	.fa__org-mots {
		position: absolute;
		left: 0;
		top: 0;
		pointer-events: none;
		font-family: var(--font-sans);
	}
	.fa__org-mots {
		z-index: 2;
	}
	.fa__bande {
		position: relative;
		z-index: 1;
		padding: 26px 12px 26px;
		border-top: 1px dashed var(--filet);
		pointer-events: none;
	}
	.fa__bande:first-of-type {
		border-top: 0;
	}
	.fa__bande h4 {
		position: absolute;
		left: 12px;
		top: 6px;
		margin: 0;
		font-size: 0.66rem;
		font-weight: 600;
		text-transform: uppercase;
		letter-spacing: 0.06em;
		color: var(--encre-3);
	}
	.fa__bande-cartes {
		display: flex;
		flex-wrap: wrap;
		justify-content: center;
		gap: 12px 26px;
	}
	.fa__noeud {
		pointer-events: auto;
		width: 214px;
		display: grid;
		grid-template-columns: auto minmax(0, 1fr) auto;
		align-items: center;
		gap: 8px;
		text-align: left;
		padding: 6px 8px;
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-m);
		background: var(--surface);
		font: inherit;
		color: var(--encre);
		cursor: pointer;
		transition: opacity 0.12s;
	}
	.fa__noeud.soi {
		border: 2px solid var(--encre);
		background: var(--surface);
	}
	.fa__noeud.cle {
		box-shadow: inset 3px 0 0 var(--action);
	}
	.fa__noeud[aria-pressed='true'],
	.fa__noeud:focus-visible {
		border-color: var(--action);
		outline: 2px solid var(--action);
		outline-offset: 1px;
	}
	.fa__noeud.eteint {
		opacity: 0.35;
	}
	.fa__noeud-texte {
		display: grid;
		min-width: 0;
	}
	.fa__noeud-texte b {
		font-size: 0.78rem;
		line-height: 1.2;
		display: -webkit-box;
		-webkit-line-clamp: 2;
		line-clamp: 2;
		-webkit-box-orient: vertical;
		overflow: hidden;
	}
	.fa__noeud-texte small {
		font-size: 0.68rem;
		color: var(--encre-3);
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
	}
	.fa__noeud-texte .fa__mot-etroit {
		color: var(--encre-2);
		white-space: normal;
	}
	.fa__plus {
		pointer-events: auto;
		align-self: center;
		font: inherit;
		font-size: 0.75rem;
		padding: 6px 12px;
		border-radius: var(--rayon-pilule);
		border: 1px dashed var(--filet-fort);
		background: var(--surface-sourde);
		color: var(--encre-2);
		cursor: pointer;
	}
	.fa__mot {
		font-size: 10.5px;
		fill: var(--encre);
		paint-order: stroke;
		stroke: var(--papier, var(--surface));
		stroke-width: 4px;
		stroke-linejoin: round;
	}
	.fa__org.etroit .fa__noeud {
		width: 100%;
	}
	.fa__fiche-tete {
		display: flex;
		gap: 10px;
		align-items: center;
		margin-right: 28px;
	}
	.fa__fiche-tete h3 {
		margin: 0;
	}
	.fa__personne {
		display: flex;
		align-items: center;
		gap: 8px;
	}
	/* Chemin */
	.fa__cible {
		display: flex;
		align-items: center;
		gap: 8px;
		margin: 6px 0 12px;
		font-size: 0.875rem;
	}
	.fa__chemin {
		list-style: none;
		margin: 0;
		padding: 0;
		max-width: 560px;
	}
	.fa__maillon {
		display: grid;
		grid-template-columns: 26px 1fr;
		gap: 8px;
		padding: 6px 0 6px 14px;
		border-left: 2px solid var(--filet-fort);
		margin-left: 18px;
		font-size: 0.8125rem;
	}
	.fa__maillon small {
		display: block;
		color: var(--encre-3);
	}
	.fa__fleche {
		color: var(--encre-3);
		font-size: 1rem;
	}
	.fa__preuve {
		display: block;
		color: var(--encre-3);
		font-size: 0.75rem;
		margin-top: 2px;
	}
	/* Circuits */
	.fa__etapes {
		list-style: none;
		margin: 0;
		padding: 0;
		counter-reset: etape;
		max-width: 820px;
	}
	.fa__etape {
		display: grid;
		grid-template-columns: 96px 1fr;
		gap: 14px;
		padding: 10px 0;
		border-bottom: 1px solid var(--filet);
	}
	.fa__etape p {
		margin: 0 0 3px;
		font-size: 0.875rem;
	}
	.fa__nature {
		align-self: start;
		font-size: 0.6875rem;
		text-transform: uppercase;
		letter-spacing: 0.05em;
		border: 1px solid var(--filet-fort);
		border-radius: var(--rayon-pilule);
		padding: 2px 8px;
		text-align: center;
		color: var(--encre-2);
	}
	.fa__etape--deliberation .fa__nature,
	.fa__etape--decision .fa__nature {
		background: var(--encre);
		border-color: var(--encre);
		color: var(--surface);
	}
	.fa__etape--controle .fa__nature,
	.fa__etape--recours .fa__nature {
		border-style: dashed;
	}
	.fa__qui {
		font-weight: 600;
	}
	.fa__delai,
	.fa__seuil {
		color: var(--encre-2);
	}
	.fa__bloque {
		border-left: 3px solid var(--terre);
		padding: 2px 0 2px 8px;
		color: var(--encre);
	}
	.fa__fondement {
		font-size: 0.75rem !important;
		color: var(--encre-3);
	}
	/* Sources */
	.fa__certitude-liste li {
		display: grid;
		grid-template-columns: 20px 220px 50px 1fr;
		gap: 8px;
		align-items: baseline;
		padding: 5px 0;
		border-bottom: 1px solid var(--filet);
		font-size: 0.8125rem;
	}
	.fa__certitude-liste small {
		color: var(--encre-3);
	}
	.fa__fondements li,
	.fa__manques li {
		font-size: 0.8125rem;
		padding: 4px 0;
		border-bottom: 1px solid var(--filet);
	}
	.fa__fondements small,
	.fa__manques small {
		display: block;
		color: var(--encre-3);
	}
	/* Fiche */
	.fa__fiche {
		border-left: 1px solid var(--filet);
		overflow: auto;
		padding: 12px 16px 20px;
		position: relative;
		background: var(--surface);
	}
	.fa__fiche h3 {
		margin: 0 30px 4px 0;
		font-size: 1.15rem;
		line-height: 1.2;
	}
	.fa__fiche .surtitre {
		margin: 0 0 2px;
	}
	.fa__fermer--fiche {
		position: absolute;
		top: 6px;
		right: 6px;
	}
	.fa__actions {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 8px 0;
	}
	.fa__contact {
		display: flex;
		flex-wrap: wrap;
		gap: 4px 12px;
		font-size: 0.8125rem;
		margin: 4px 0 8px;
	}
	.fa__liste li {
		font-size: 0.8125rem;
		padding: 2px 0;
	}
	.fa__relations li {
		font-size: 0.8125rem;
		padding: 5px 0;
		border-bottom: 1px solid var(--filet);
	}
	.fa__relations small {
		display: block;
		color: var(--encre-2);
		font-size: 0.75rem;
	}
	@media (max-width: 1100px) {
		.fa__corps.avec-fiche {
			grid-template-columns: minmax(0, 1fr);
		}
		.fa__fiche {
			position: absolute;
			right: 0;
			top: 0;
			bottom: 0;
			width: min(340px, 100%);
			box-shadow: -8px 0 24px rgb(0 0 0 / 0.12);
			z-index: 2;
		}
	}
	@media (max-width: 760px) {
		.fa {
			padding: 0;
		}
		.fa__fenetre {
			height: 100%;
			border-radius: 0;
			border: 0;
			grid-template-columns: minmax(0, 1fr);
			grid-template-rows: auto auto minmax(0, 1fr);
		}
		.fa__tete {
			flex-wrap: wrap;
			gap: 6px 12px;
			padding: 10px 12px 8px 16px;
		}
		.fa__tete > div:first-child {
			flex-basis: calc(100% - 50px);
		}
		.fa__politique {
			order: 3;
			flex-basis: 100%;
		}
		.fa__sous-themes {
			order: 4;
			flex-wrap: nowrap;
			overflow-x: auto;
			padding-bottom: 2px;
		}
		.fa__sous-themes button {
			flex: none;
		}
		.fa__politique--ligne {
			flex-wrap: wrap;
		}
		.fa__politique select {
			max-width: none;
			width: 100%;
		}
		.fa__questions {
			border-right: 0;
			border-bottom: 1px solid var(--filet);
			display: flex;
			overflow-x: auto;
			padding: 6px;
		}
		.fa__questions button {
			flex: 0 0 auto;
			grid-template-columns: 22px auto;
			padding: 6px 8px;
		}
		.fa__questions small {
			display: none;
		}
		.fa__contenu {
			padding: 12px 16px 24px;
		}
		.fa__fiche {
			top: auto;
			width: 100%;
			max-height: 70%;
			border-left: 0;
			border-top: 1px solid var(--filet-fort);
			box-shadow: 0 -8px 24px rgb(0 0 0 / 0.14);
		}
		.fa__etape {
			grid-template-columns: 1fr;
			gap: 4px;
		}
		.fa__nature {
			justify-self: start;
		}
		.fa__certitude-liste li {
			grid-template-columns: 20px 1fr 40px;
		}
		.fa__certitude-liste small {
			grid-column: 2 / -1;
		}
	}
</style>
