import { lireCouche, lireCouches, lireFond, lireMeta } from '#lib/server/donnees.js';

export const entries = () => lireCouches().map((c) => ({ couche: c.slug }));

export function load({ params }) {
	const { largeur, hauteur } = lireFond();
	return {
		couche: lireCouche(params.couche),
		couches: lireCouches().map(({ slug, titre, theme }) => ({ slug, titre, theme })),
		themes: lireMeta().themes.map(({ theme, slug }) => ({ theme, slug })),
		dimensions: { largeur, hauteur }
	};
}
