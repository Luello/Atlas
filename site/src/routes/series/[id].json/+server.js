import { json } from '@sveltejs/kit';
import { lireSerie, listerSlugs } from '#lib/server/donnees.js';

// Séries de l'axe du temps, demandées à la volée par « Lire le territoire ».
export const prerender = true;
export const entries = () => listerSlugs('series').map((id) => ({ id }));
export const GET = ({ params }) => json(lireSerie(params.id));
