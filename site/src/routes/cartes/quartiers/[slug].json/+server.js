import { json } from '@sveltejs/kit';
import { lireMeta, lireVues, listerSlugs } from '#lib/server/donnees.js';

// Quartiers (IRIS) d'une commune, posés sur le fond du département par leur transformation : demandés seulement
// quand on active ce calque sur la carte d'accueil de la commune.
const vue = (slug, id) => (lireVues('communes', slug).demographie ?? []).find((v) => v.id === id) ?? null;
const carte = (slug) => {
	const v = vue(slug, 'carte_quartiers');
	return v?.transformation ? v : null;
};
export const prerender = true;
export const entries = () =>
	listerSlugs('communes')
		.filter((s) => carte(s))
		.map((slug) => ({ slug }));
export const GET = ({ params }) => {
	const v = carte(params.slug);
	if (!v) return json(null);
	// Période et source des valeurs : celles du tableau par quartier dont la carte reprend les chiffres (RG37).
	const grille = vue(params.slug, 'quartiers');
	const meta = lireMeta();
	return json({
		titre: v.titre,
		transformation: v.transformation,
		quartiers: v.quartiers,
		couches: v.couches,
		notes: v.notes,
		periode: grille?.periode ?? null,
		source: [meta.sources[grille?.source]?.producteur, meta.sources[v.source]?.producteur].filter(Boolean).join(' ; ')
	});
};
