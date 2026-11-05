import { lireIndex, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const index = lireIndex();
	return {
		index,
		meta: lireMeta(),
		epci: index.filter((e) => e.t === 'epci').sort((a, b) => a.n.localeCompare(b.n, 'fr'))
	};
}
