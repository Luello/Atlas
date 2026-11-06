import { lireIndex, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const lettre = (nom) => nom.normalize('NFD').replace(/[̀-ͯ]/g, '')[0].toUpperCase();
	const groupes = new Map();
	const index = lireIndex();
	for (const e of index.filter((e) => e.t === 'commune').sort((a, b) => a.n.localeCompare(b.n, 'fr'))) {
		const l = lettre(e.n);
		if (!groupes.has(l)) groupes.set(l, []);
		groupes.get(l).push({ n: e.n, s: e.s, cp: e.cp });
	}
	return {
		meta: { departement: lireMeta().departement },
		epci: index.filter((e) => e.t === 'epci').sort((a, b) => a.n.localeCompare(b.n, 'fr')).map(({ n, s }) => ({ n, s })),
		groupes: [...groupes].map(([lettre, communes]) => ({ lettre, communes }))
	};
}
