import { lireCatalogue, lireCouches, lireFond, lireMeta, lireVuesDepartement } from '#lib/server/donnees.js';

export const entries = () => lireMeta().themes.map((t) => ({ theme: t.slug }));

export function load({ params }) {
	const meta = lireMeta();
	const theme = meta.themes.find((t) => t.slug === params.theme);
	const vues = lireVuesDepartement()[params.theme] ?? [];
	const utiles = new Set(vues.map((v) => v.source).filter(Boolean));
	const liste = meta.themes.filter((t) => t.disponible);
	const i = liste.findIndex((t) => t.slug === params.theme);
	return {
		theme,
		departement: meta.departement,
		miseAJour: meta.mise_a_jour,
		vues,
		sources: Object.fromEntries([...utiles].map((s) => [s, { nom: meta.sources[s].nom, producteur: meta.sources[s].producteur }])),
		indicateurs: lireCatalogue().filter((e) => e.theme === theme.theme),
		cartes: lireCouches().filter((c) => c.theme === theme.theme).map(({ slug, titre, unite, source }) => ({ slug, titre, unite, source })),
		dimensions: { largeur: lireFond().largeur, hauteur: lireFond().hauteur },
		precedent: i > 0 ? liste[i - 1] : null,
		suivant: i >= 0 ? (liste[i + 1] ?? null) : null
	};
}
