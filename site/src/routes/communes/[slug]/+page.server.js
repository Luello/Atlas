import { lireFiche, listerSlugs } from '#lib/server/donnees.js';

export const entries = () => listerSlugs('communes').map((slug) => ({ slug }));

export function load({ params }) {
	return { fiche: lireFiche('communes', params.slug) };
}
