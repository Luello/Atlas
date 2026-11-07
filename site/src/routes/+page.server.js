import { lireCatalogue, lireCouches, lireFond, lireIndex, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const index = lireIndex();
	const meta = lireMeta();
	const catalogue = lireCatalogue();
	return {
		departement: meta.departement,
		themes: meta.themes,
		cartes: ['densite-de-population', 'niveau-de-vie-median', 'espaces-naturels-agricoles-et-forestiers-consommes']
			.map((slug) => lireCouches().find((c) => c.slug === slug))
			.filter(Boolean)
			.map(({ slug, titre, unite, source }) => ({ slug, titre, unite, source })),
		dimensions: { largeur: lireFond().largeur, hauteur: lireFond().hauteur },
		sources: Object.values(meta.sources).filter((s) => s.fichiers.length).length,
		nbCommunes: index.filter((e) => e.t === 'commune').length,
		nbIndicateurs: catalogue.length,
		nbCalcules: catalogue.filter((e) => e.calcule).length,
		epci: index.filter((e) => e.t === 'epci').sort((a, b) => a.n.localeCompare(b.n, 'fr')).map(({ n, s, p }) => ({ n, s, p }))
	};
}
