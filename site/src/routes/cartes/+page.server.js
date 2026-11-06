import { lireCouches, lireFond, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const meta = lireMeta();
	const couches = lireCouches();
	const { largeur, hauteur } = lireFond();
	return {
		departement: meta.departement,
		dimensions: { largeur, hauteur },
		groupes: meta.themes
			.map((t) => ({ theme: t.theme, slug: t.slug, couches: couches.filter((c) => c.theme === t.theme) }))
			.filter((g) => g.couches.length)
	};
}
