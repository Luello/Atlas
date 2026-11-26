import { json } from '@sveltejs/kit';
import { lireDetailActeurs, listerSlugs } from '#lib/server/donnees.js';

// Fiches détaillées des acteurs d'une commune (ou d'un paquet de ses employeurs), demandées à l'ouverture d'une fenêtre.
export const prerender = true;
export const entries = () => listerSlugs('cartes/acteurs').map((cle) => ({ cle }));
export const GET = ({ params }) => json(lireDetailActeurs(params.cle));
