import { lireIndex, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const lettre = (nom) => nom.normalize('NFD').replace(/[̀-ͯ]/g, '')[0].toUpperCase();
	const groupes = new Map();
	for (const e of lireIndex()
		.filter((e) => e.t === 'commune')
		.sort((a, b) => a.n.localeCompare(b.n, 'fr'))) {
		const l = lettre(e.n);
		if (!groupes.has(l)) groupes.set(l, []);
		groupes.get(l).push({ n: e.n, s: e.s, cp: e.cp });
	}
	return { meta: lireMeta(), groupes: [...groupes].map(([lettre, communes]) => ({ lettre, communes })) };
}
