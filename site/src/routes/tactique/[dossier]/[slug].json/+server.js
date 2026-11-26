import { json } from '@sveltejs/kit';
import { existeTactique, lireTactique, listerSlugs } from '#lib/server/donnees.js';

// Carte tactique d'un territoire : demandée par la carte de l'onglet « Territoire » à l'ouverture de la page.
const DOSSIERS = ['communes', 'intercommunalites', 'departements'];
export const prerender = true;
export const entries = () =>
	DOSSIERS.flatMap((dossier) =>
		listerSlugs(dossier)
			.filter((slug) => existeTactique(dossier, slug))
			.map((slug) => ({ dossier, slug }))
	);
export const GET = ({ params }) => json(lireTactique(params.dossier, params.slug));
