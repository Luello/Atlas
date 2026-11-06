import { lireCouches, lireFond, lireIndicateur, listerSlugs } from '#lib/server/donnees.js';

export const entries = () => listerSlugs('indicateurs').map((slug) => ({ slug }));
export const load = ({ params }) => {
	const { largeur, hauteur } = lireFond();
	return {
		f: lireIndicateur(params.slug),
		carte: lireCouches().find((c) => c.fiche === params.slug)?.slug ?? null,
		dimensions: { largeur, hauteur }
	};
};
