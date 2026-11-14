import { lireIndex, lireMeta } from '#lib/server/donnees.js';

export function load() {
	const meta = lireMeta();
	// Les territoires à choisir : communes, intercommunalités et département, par ordre alphabétique.
	const territoires = lireIndex()
		.filter((e) => ['commune', 'epci', 'departement'].includes(e.t))
		.map(({ t, c, n, s }) => ({ t, c, n, s }))
		.sort((a, b) => a.n.localeCompare(b.n, 'fr'));
	return { territoires, themes: meta.themes.map((t) => t.theme), miseAJour: meta.mise_a_jour };
}
