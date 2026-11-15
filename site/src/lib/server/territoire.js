// Ce que chaque page d'un territoire reçoit : seulement ses données, pour garder des pages légères (H2).
import { lireCatalogue, lireCouches, lireFiche, lireFond, lireMeta, lireSource, lireVues, listerSlugs } from './donnees.js';

const themesDisponibles = () => lireMeta().themes.filter((t) => t.disponible);

export const entreesTerritoire = (dossier) => listerSlugs(dossier).map((slug) => ({ slug }));

export const entreesThemes = (dossier) =>
	listerSlugs(dossier).flatMap((slug) => themesDisponibles().map((t) => ({ slug, theme: t.slug })));

/** En-tête commun : identité du territoire et navigation entre ses pages. */
export function coquille(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const familleDe = Object.fromEntries(lireMeta().themes.map((x) => [x.theme, x.famille]));
	return {
		territoire: {
			type: f.type,
			code: f.code,
			nom: f.nom,
			slug: f.slug,
			cartouche: f.cartouche,
			fil: f.fil,
			epci: f.epci ?? null,
			groupe: f.groupe ?? null,
			groupe_lien: f.groupe_lien ?? null,
			groupe_taille: f.groupe_taille ?? null,
			situation: f.situation ?? null,
			themes: f.themes.map(({ theme, slug: s, disponible, attention, forts }) => ({
				theme,
				slug: s,
				disponible,
				attention,
				forts,
				famille: familleDe[theme] ?? null
			}))
		}
	};
}

export function portrait(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const familleDe = Object.fromEntries(lireMeta().themes.map((x) => [x.theme, x.famille]));
	const themeDe = Object.fromEntries(f.indicateurs.map((b) => [b.id, b.theme_slug]));
	const cartes =
		f.portrait ??
		f.indicateurs.filter((b) => b.portrait).map(({ id, libelle, unite, etat, valeur_texte }) => ({ id, libelle, unite, etat, valeur_texte, ancre: true }));
	const { largeur, hauteur } = lireFond();
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		enjeux: f.enjeux ?? [],
		cartes,
		dimensions: { largeur, hauteur },
		points: f.points ?? null,
		themes: f.themes.map((x) => ({ ...x, famille: familleDe[x.theme] ?? null })),
		non_dit: f.non_dit,
		communes: f.communes ?? null,
		voisines: f.voisines ?? [],
		intercommunalites: f.intercommunalites ?? null,
		outils: f.outils ?? [],
		themeDe
	};
}

export function pageTheme(dossier, slug, themeSlug) {
	const f = lireFiche(dossier, slug);
	const meta = lireMeta();
	const liste = themesDisponibles();
	const i = liste.findIndex((t) => t.slug === themeSlug);
	const methodes = Object.fromEntries(lireCatalogue().map((e) => [e.id, e.methode]));
	const blocs = f.indicateurs.filter((b) => b.theme_slug === themeSlug).map((b) => ({ ...b, methode: methodes[b.id] ?? null }));
	const ids = new Set(blocs.map((b) => b.id));
	const garder = (l) => (l ?? []).filter((p) => ids.has(p.indicateur));
	const vues = lireVues(dossier, slug)[themeSlug] ?? [];
	const utiles = new Set(vues.map((v) => v.source).filter(Boolean)); // une vue de renvoi n'a pas de source
	return {
		theme: liste[i],
		blocs,
		points: f.points ? { attention: garder(f.points.attention), forts: garder(f.points.forts) } : null,
		vues,
		sources: Object.fromEntries([...utiles].map((s) => [s, { nom: meta.sources[s].nom, producteur: meta.sources[s].producteur }])),
		cartes: lireCouches().filter((c) => c.theme === liste[i].theme).map(({ slug: s2, titre }) => ({ slug: s2, titre })),
		precedent: liste[i - 1] ?? null,
		suivant: liste[i + 1] ?? null,
		departement: meta.departement
	};
}

export function pageComparaison(dossier, slug) {
	const f = lireFiche(dossier, slug);
	return {
		blocs: f.indicateurs
			.filter((b) => b.comparaison)
			.map(({ id, libelle, unite, theme, theme_slug, valeur, valeur_texte, comparaison, source, periode }) => ({
				id,
				libelle,
				unite,
				theme,
				theme_slug,
				valeur,
				valeur_texte,
				comparaison,
				periode,
				source: source.producteur,
				source_nom: source.nom
			})),
		masques: f.indicateurs.filter((b) => b.comparaison_masquee).map((b) => b.libelle)
	};
}

/** Fiche d'une page (F-DOC-01) : seulement des textes déjà composés par modèles et les chiffres clés des thèmes,
 * avec la valeur du département en repère. Ni classement, ni points d'attention (leur affichage reste à décider),
 * ni enjeux croisés (provisoires, et trop longs pour tenir sur la page). */
export function ficheImprimable(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const parId = Object.fromEntries(f.indicateurs.map((b) => [b.id, b]));
	const themes = f.themes
		.filter((t) => t.disponible)
		.map((t) => ({
			theme: t.theme,
			lignes: (t.cartes ?? [])
				.map((c) => parId[c.id])
				.filter(Boolean)
				.map((b) => ({
					id: b.id,
					libelle: b.libelle,
					etat: b.etat,
					valeur_texte: b.valeur_texte,
					unite: b.unite,
					periode: b.periode,
					departement: b.references?.find((r) => r.niveau === 'departement')?.valeur_texte ?? null,
					producteur: b.source?.producteur ?? null
				}))
		}))
		.filter((t) => t.lignes.length);
	const producteurs = [...new Set(themes.flatMap((t) => t.lignes.map((l) => l.producteur)).filter(Boolean))].sort((a, b) =>
		a.localeCompare(b, 'fr')
	);
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		themes,
		producteurs,
		departement: lireMeta().departement.nom
	};
}

/** Ce que les documents de l'espace « Produire » partagent : repères, aides reçues, élus, sources. */
function socleDocuments(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const vues = lireVues(dossier, slug);
	const meta = lireMeta();
	const vue = (theme, id) => (vues[theme] ?? []).find((v) => v.id === id) ?? null;
	const ref = (b, niveau) => b.references?.find((r) => r.niveau === niveau)?.valeur_texte ?? null;
	const indicateurs = f.indicateurs
		.filter((b) => b.etat === 'valeur' || b.etat === 'zero')
		.map((b) => ({
			id: b.id,
			theme: b.theme,
			libelle: b.libelle,
			valeur_texte: b.valeur_texte,
			unite: b.unite,
			periode: b.periode,
			phrase: b.phrase,
			departement: ref(b, 'departement'),
			france: ref(b, 'france'),
			source: b.source?.producteur ?? null,
			portrait: Boolean(b.portrait)
		}));
	const subventions = vue('finances-locales', 'subventions');
	const projets = vue('finances-locales', 'projets')?.lignes ?? [];
	const executif = vue('acteurs-et-gouvernance', f.type === 'commune' ? 'executif_communal' : 'executif_intercommunal');
	return { f, meta, vue, indicateurs, subventions, projets, executif };
}

/** Note de synthèse avant une réunion : l'essentiel en une page, avec une place pour les notes. */
export function noteReunion(dossier, slug) {
	const { f, meta, vue, indicateurs, subventions, projets, executif } = socleDocuments(dossier, slug);
	const lignes = executif?.lignes ?? [];
	const tete = lignes.find((l) => /^(maire|président)/i.test(l.libelle)) ?? null;
	const adjoints = lignes.filter((l) => /adjoint|vice-président/i.test(l.libelle)).length;
	const elus = [
		...(tete ? [tete] : []),
		...(adjoints ? [{ libelle: f.type === 'commune' ? 'Adjoints' : 'Vice-présidents', valeur_texte: String(adjoints) }] : []),
		...(vue('acteurs-et-gouvernance', 'conseillers_departementaux')?.lignes ?? []),
		...(vue('acteurs-et-gouvernance', 'parlementaires')?.lignes ?? []).filter((l) => /^Député/.test(l.libelle))
	];
	const producteurs = [
		...new Set([...indicateurs.filter((i) => i.portrait).map((i) => i.source), meta.sources[executif?.source]?.producteur, meta.sources[subventions?.source]?.producteur].filter(Boolean))
	].sort((a, b) => a.localeCompare(b, 'fr'));
	return {
		resume: f.resume,
		quiVitIci: (f.qui_vit_ici ?? []).slice(0, 3),
		reperes: indicateurs.filter((i) => i.portrait),
		elus,
		programmes: vue('acteurs-et-gouvernance', 'dispositifs')?.lignes ?? [],
		aides: subventions ? { lecture: subventions.lecture, projets: projets.slice(0, 4) } : null,
		producteurs,
		departement: meta.departement.nom
	};
}

/** Kit « dossier de subvention » (F-DOC-03) : indicateurs de contexte au choix, aides déjà reçues, sources. */
export function kitSubvention(dossier, slug) {
	const { f, meta, indicateurs, subventions, projets } = socleDocuments(dossier, slug);
	const rang = (th) => meta.themes.findIndex((x) => x.theme === th);
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		indicateurs: [...indicateurs].sort((a, b) => rang(a.theme) - rang(b.theme)),
		aides: subventions ? { lecture: subventions.lecture, periode: subventions.periode, projets } : null,
		sourceAides: subventions ? meta.sources[subventions.source]?.producteur : null,
		departement: meta.departement.nom
	};
}

/** Une vue détaillée en tableau de document : répartition, faits ou grille ; les courbes restent sur la fiche. */
function vueEnTableau(v, meta, nom) {
	if (!v || !v.lignes?.length) return null;
	const source = [meta.sources[v.source]?.producteur, v.periode].filter(Boolean).join(', ');
	if (v.type === 'repartition') {
		const refs = v.lignes[0]?.refs?.map((r) => r.nom) ?? [];
		const effectifs = v.lignes.some((l) => l.valeur_texte);
		return {
			type: 'tableau',
			titre: v.titre,
			entetes: ['', ...(effectifs ? ['Effectif'] : []), `${nom}${v.unite ? ` (${v.unite})` : ''}`, ...refs],
			lignes: v.lignes.map((l) => [l.libelle, ...(effectifs ? [l.valeur_texte ?? '—'] : []), l.mesure_texte ?? '—', ...(l.refs ?? []).map((r) => r.mesure_texte ?? '—')]),
			source
		};
	}
	if (v.type === 'faits') {
		return { type: 'tableau', titre: v.titre, entetes: ['Repère', 'Valeur'], lignes: v.lignes.map((l) => [l.libelle, l.valeur_texte ?? '—']), source };
	}
	if (v.type === 'grille') {
		const n = v.lignes[0]?.cellules?.length ?? 0;
		const entetes = v.entetes.length === n + 1 ? v.entetes : ['', ...v.entetes];
		return {
			type: 'tableau',
			titre: v.titre,
			entetes,
			lignes: v.lignes.map((l) => [l.precision ? `${l.libelle} (${l.precision})` : l.libelle, ...l.cellules.map((c) => c.texte ?? '—')]),
			source
		};
	}
	return null;
}

// Plan type de l'analyse des besoins sociaux (propositions/kits-documents.md) : indicateurs et vues de chaque partie.
const PLAN_ABS = [
	{ id: 'presentation', titre: 'Présentation du territoire', indicateurs: ['D01', 'D02', 'D03N', 'D03M', 'C01'], vues: [['demographie', 'populations_legales'], ['contexte-territorial', 'aire_attraction']] },
	{ id: 'familles', titre: 'Familles et enfance', indicateurs: ['D08', 'D06', 'ED1'], vues: [['demographie', 'familles'], ['education', 'ecoles']] },
	{ id: 'ages', titre: 'Personnes âgées et autonomie', indicateurs: ['D04', 'D05', 'D07'], vues: [['demographie', 'ages'], ['demographie', 'personnes_seules'], ['demographie', 'vieillissement'], ['demographie', 'ages_projetes']] },
	{ id: 'revenus', titre: 'Revenus et précarité', indicateurs: ['R01', 'R02', 'R05', 'R03', 'R03I'], vues: [['revenus-et-social', 'niveaux'], ['revenus-et-social', 'tranches_rfr']] },
	{ id: 'emploi', titre: 'Emploi et insertion', indicateurs: ['E03', 'E06', 'ED2'], vues: [['emploi-et-economie', 'activite'], ['education', 'diplomes'], ['demographie', 'categories_sociales']] },
	{ id: 'logement', titre: 'Logement', indicateurs: ['L04', 'L01V', 'L02', 'L06', 'L05'], vues: [['logement', 'statut'], ['logement', 'sru']] },
	{ id: 'services', titre: 'Santé et accès aux services', indicateurs: ['S01', 'Q01', 'M02', 'M01', 'N01'], vues: [['sante', 'autres_soignants'], ['mobilites', 'voitures']] },
	{ id: 'quartiers', titre: 'Lecture par quartier', indicateurs: [], vues: [['demographie', 'quartiers']] }
];
const A_COMPLETER_ABS = [
	{ id: 'besoins', titre: 'Besoins exprimés par les habitants et les partenaires', texte: 'enquêtes, permanences, remontées des services et des associations.' },
	{ id: 'offre', titre: "Offre d'action sociale existante et partenaires", texte: 'dispositifs du CCAS ou du CIAS, du département, de la CAF et des associations ; places et files actives.' },
	{ id: 'orientations', titre: "Enjeux et orientations retenus par le conseil d'administration", texte: 'priorités, publics, actions et calendrier.' }
];

/** Kit « analyse des besoins sociaux » (F-DOC-02) : le socle statistique, partie par partie, en blocs prêts à exporter.
 * Il assemble des phrases composées par modèles et des tableaux sourcés ; les parties qualitatives restent à écrire. */
export function kitABS(dossier, slug) {
	const { f, meta, vue, indicateurs } = socleDocuments(dossier, slug);
	const parId = Object.fromEntries(indicateurs.map((i) => [i.id, i]));
	const avecDepartement = f.type !== 'departement';
	const parties = PLAN_ABS.map((p) => {
		const retenus = p.indicateurs.map((id) => parId[id]).filter(Boolean);
		const blocs = [];
		const phrases = retenus.map((i) => i.phrase).filter(Boolean);
		if (phrases.length) blocs.push({ type: 'paragraphe', texte: phrases.join(' ') });
		if (retenus.length) {
			blocs.push({
				type: 'tableau',
				titre: 'Indicateurs',
				entetes: ['Indicateur', f.nom, ...(avecDepartement ? [meta.departement.nom] : []), 'France', 'Année', 'Source'],
				lignes: retenus.map((i) => [
					i.libelle,
					`${i.valeur_texte}${i.unite ? ` ${i.unite}` : ''}`,
					...(avecDepartement ? [i.departement ?? '—'] : []),
					i.france ?? '—',
					i.periode ?? '',
					i.source ?? ''
				])
			});
		}
		for (const [theme, id] of p.vues) {
			const v = vue(theme, id);
			const t = vueEnTableau(v, meta, f.nom);
			if (!t) continue;
			if (v.lecture && !phrases.some((ph) => ph.includes(v.lecture))) blocs.push({ type: 'paragraphe', texte: v.lecture });
			blocs.push(t);
		}
		const sources = [...new Set([...retenus.map((i) => i.source), ...p.vues.map(([th, id]) => meta.sources[vue(th, id)?.source]?.producteur)].filter(Boolean))];
		return { id: p.id, titre: p.titre, blocs, sources };
	}).filter((p) => p.blocs.length);
	return {
		resume: f.resume,
		parties,
		aCompleter: A_COMPLETER_ABS,
		departement: meta.departement.nom
	};
}

export function pageSources(dossier, slug) {
	const f = lireFiche(dossier, slug);
	// Annexe des sources (F-DOC-05) : celles des indicateurs et celles des vues détaillées, avec leur date.
	const vus = new Map();
	const entree = (id) => {
		if (!vus.has(id)) {
			const s = lireSource(id);
			vus.set(id, { id, nom: s.nom, producteur: s.producteur, licence: s.licence, acquis_le: s.acquis_le, fichiers: s.fichiers.map((x) => x.url), indicateurs: [], vues: [] });
		}
		return vus.get(id);
	};
	for (const b of f.indicateurs) entree(b.source.id).indicateurs.push(b.libelle);
	for (const liste of Object.values(lireVues(dossier, slug))) {
		for (const v of liste) if (v.source && !entree(v.source).vues.includes(v.titre)) entree(v.source).vues.push(v.titre);
	}
	return {
		resume: f.resume,
		sources: [...vus.values()].sort((a, b) => a.producteur.localeCompare(b.producteur, 'fr') || a.nom.localeCompare(b.nom, 'fr')),
		lignes: f.indicateurs.map((b) => ({
			theme: b.theme,
			libelle: b.libelle,
			valeur: b.valeur_texte,
			unite: b.unite,
			periode: b.periode,
			etat: b.etat,
			fiabilite: b.fiabilite_mot,
			source: b.source.producteur
		}))
	};
}

export { lireCatalogue };
