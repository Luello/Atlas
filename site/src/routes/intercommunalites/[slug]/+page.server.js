import { lireFiche, listerSlugs } from '#lib/server/donnees.js';

export const entries = () => listerSlugs('intercommunalites').map((slug) => ({ slug }));

export function load({ params }) {
	return { fiche: lireFiche('intercommunalites', params.slug) };
}
