import { json } from '@sveltejs/kit';
import { existeActeurs, lireActeurs, listerSlugs } from '#lib/server/donnees.js';

// Politiques d'un territoire lues par acteur : demandées à l'ouverture de l'onglet « Acteurs » de sa carte.
const DOSSIERS = ['communes', 'intercommunalites', 'departements'];
export const prerender = true;
export const entries = () =>
	DOSSIERS.flatMap((dossier) =>
		listerSlugs(dossier)
			.filter((slug) => existeActeurs(dossier, slug))
			.map((slug) => ({ dossier, slug }))
	);
export const GET = ({ params }) => json(lireActeurs(params.dossier, params.slug));
