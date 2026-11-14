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
