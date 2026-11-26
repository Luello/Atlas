import { resolve } from '$app/paths';

const DOSSIERS = { commune: 'communes', epci: 'intercommunalites', departement: 'departements' };

/** Adresse de la fiche d'un territoire ; null pour les niveaux sans fiche dans le prototype. */
export function lienTerritoire(niveau, slug) {
	if (!slug) return null;
	if (niveau === 'commune') return resolve('/communes/[slug]', { slug }) + '/';
	if (niveau === 'epci') return resolve('/intercommunalites/[slug]', { slug }) + '/';
	if (niveau === 'departement') return resolve('/departements/[slug]', { slug }) + '/';
	return null;
}

/** Page d'un thème pour un territoire. */
export function lienTheme(niveau, slug, theme) {
	if (niveau === 'commune') return resolve('/communes/[slug]/[theme]', { slug, theme }) + '/';
	if (niveau === 'departement') return resolve('/departements/[slug]/[theme]', { slug, theme }) + '/';
	return resolve('/intercommunalites/[slug]/[theme]', { slug, theme }) + '/';
}

/** Vue d'ensemble des thèmes d'un territoire (ce qui distingue, thèmes à approfondir, ce que la fiche ne dit pas). */
export function lienThemes(niveau, slug) {
	if (niveau === 'commune') return resolve('/communes/[slug]/themes', { slug }) + '/';
	if (niveau === 'departement') return resolve('/departements/[slug]/themes', { slug }) + '/';
	return resolve('/intercommunalites/[slug]/themes', { slug }) + '/';
}

export function lienComparaison(slug) {
	return resolve('/communes/[slug]/comparaison', { slug }) + '/';
}

export function lienSources(niveau, slug) {
	if (niveau === 'commune') return resolve('/communes/[slug]/sources', { slug }) + '/';
	if (niveau === 'departement') return resolve('/departements/[slug]/sources', { slug }) + '/';
	return resolve('/intercommunalites/[slug]/sources', { slug }) + '/';
}

/** Fiche d'une page à imprimer (commune ou intercommunalité). */
export function lienFiche(niveau, slug) {
	if (niveau === 'commune') return resolve('/communes/[slug]/fiche', { slug }) + '/';
	if (niveau === 'departement') return resolve('/departements/[slug]/fiche', { slug }) + '/';
	return resolve('/intercommunalites/[slug]/fiche', { slug }) + '/';
}

/** Comparaison libre (F-CMP-04), avec les territoires donnés par leur code officiel. */
export const lienComparer = (codes = []) => resolve('/comparer') + '/' + (codes.length ? `?t=${codes.join(',')}` : '');

/** Espace « Produire » d'un territoire et ses documents. */
const DOSSIER_NIVEAU = { commune: 'communes', epci: 'intercommunalites', departement: 'departements' };
export const lienProduire = (niveau, slug, doc = '') => `${resolve('/')}${DOSSIER_NIVEAU[niveau]}/${slug}/produire/${doc ? `${doc}/` : ''}`;

/** Fiche d'une source (F-QUA-03). */
export const lienSource = (id) => resolve('/sources-et-methode/sources/[id]', { id: id.toLowerCase() }) + '/';
export const lienGlossaire = () => resolve('/sources-et-methode/glossaire') + '/';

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
