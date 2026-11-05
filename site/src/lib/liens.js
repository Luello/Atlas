import { resolve } from '$app/paths';

/** Adresse de la fiche d'un territoire ; null pour les niveaux sans fiche dans le prototype. */
export function lienTerritoire(niveau, slug) {
	if (!slug) return null;
	if (niveau === 'commune') return resolve('/communes/[slug]', { slug });
	if (niveau === 'epci') return resolve('/intercommunalites/[slug]', { slug });
	return null;
}

export const NOMS_NIVEAUX = {
	france: 'France',
	region: 'Région',
	departement: 'Département',
	epci: 'Intercommunalité',
	commune: 'Commune'
};

/** Thèmes dans l'ordre du registre des indicateurs. */
export function parTheme(blocs) {
	const themes = new Map();
	for (const b of blocs) {
		if (!themes.has(b.theme)) themes.set(b.theme, []);
		themes.get(b.theme).push(b);
	}
	return [...themes].map(([theme, liste]) => ({ theme, ancre: ancre(theme), blocs: liste }));
}

export function ancre(texte) {
	return 'theme-' + texte.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
}
