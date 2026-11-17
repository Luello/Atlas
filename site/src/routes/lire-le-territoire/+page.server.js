import { lireAnalyse, lireCatalogue, lireFond, lireGlossaire, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const { largeur, hauteur } = lireFond();
	const meta = lireMeta();
	const analyse = lireAnalyse();
	return {
		// La nuance du conseil municipal reste un contexte, sur la carte d'un territoire : jamais croisée ici avec un
		// indicateur (neutralité du service, décision à confirmer par T).
		analyse: { ...analyse, dimensions: analyse.dimensions.map((d) => ({ ...d, aplats: d.aplats.filter((c) => !c.categories) })) },
		// Définitions courtes, pour les infobulles : seulement ce que l'espace affiche.
		definitions: Object.fromEntries(lireCatalogue().map((e) => [e.slug, e.definition])),
		glossaire: lireGlossaire().map(({ terme, definition }) => ({ terme, definition })),
		departement: meta.departement,
		// Familles de provenance (statistique publique, registre…) : l'origine de chaque couche.
		familles: meta.provenances ?? {},
		miseAJour: meta.mise_a_jour,
		dimensions: { largeur, hauteur }
	};
}
