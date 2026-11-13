import { resolve } from '$app/paths';

const DOSSIERS = { commune: 'communes', epci: 'intercommunalites' };

/** Adresse de la fiche d'un territoire ; null pour les niveaux sans fiche dans le prototype. */
export function lienTerritoire(niveau, slug) {
	if (!slug) return null;
	if (niveau === 'commune') return resolve('/communes/[slug]', { slug }) + '/';
	if (niveau === 'epci') return resolve('/intercommunalites/[slug]', { slug }) + '/';
	return null;
}

/** Page d'un thème pour un territoire. */
export function lienTheme(niveau, slug, theme) {
	return niveau === 'commune'
		? resolve('/communes/[slug]/[theme]', { slug, theme }) + '/'
		: resolve('/intercommunalites/[slug]/[theme]', { slug, theme }) + '/';
}

export function lienComparaison(slug) {
	return resolve('/communes/[slug]/comparaison', { slug }) + '/';
}

export function lienSources(niveau, slug) {
	return niveau === 'commune'
		? resolve('/communes/[slug]/sources', { slug }) + '/'
		: resolve('/intercommunalites/[slug]/sources', { slug }) + '/';
}

/** Fiche d'une page à imprimer (commune ou intercommunalité). */
export function lienFiche(niveau, slug) {
	return niveau === 'commune'
		? resolve('/communes/[slug]/fiche', { slug }) + '/'
		: resolve('/intercommunalites/[slug]/fiche', { slug }) + '/';
}

export const lienCentreTheme = (theme) => resolve('/indicateurs/themes/[theme]', { theme }) + '/';
export const lienIndicateur = (slug) => resolve('/indicateurs/[slug]', { slug }) + '/';
export const lienCarte = (couche) => resolve('/cartes/[couche]', { couche }) + '/';
export const lienApercu = (nom) => resolve('/cartes/apercus/[nom].svg', { nom });
export const dossierDe = (niveau) => DOSSIERS[niveau];

export const NOMS_NIVEAUX = {
	france: 'France',
	region: 'Région',
	departement: 'Département',
	epci: 'Intercommunalité',
	commune: 'Commune'
};
