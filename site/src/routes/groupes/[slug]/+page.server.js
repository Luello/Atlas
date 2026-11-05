import { lireFiche, listerSlugs } from '#lib/server/donnees.js';

export const entries = () => listerSlugs('groupes').map((slug) => ({ slug }));

export function load({ params }) {
	return { groupe: lireFiche('groupes', params.slug) };
}
