import { lireAnalyse, lireCatalogue, lireFond, lireGlossaire, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const { largeur, hauteur } = lireFond();
	const meta = lireMeta();
	return {
		analyse: lireAnalyse(),
		// Définitions courtes, pour les infobulles : seulement ce que l'espace affiche.
		definitions: Object.fromEntries(lireCatalogue().map((e) => [e.slug, e.definition])),
		glossaire: lireGlossaire().map(({ terme, definition }) => ({ terme, definition })),
		departement: meta.departement,
		miseAJour: meta.mise_a_jour,
		dimensions: { largeur, hauteur }
	};
}
