import { json } from '@sveltejs/kit';
import { lireCouche, lireCouches } from '#lib/server/donnees.js';

// Valeurs d'une couche, demandées à la volée par « Lire le territoire » : rien n'alourdit les autres pages.
export const prerender = true;
export const entries = () => lireCouches().map((c) => ({ slug: c.slug }));
export const GET = ({ params }) => json(lireCouche(params.slug));
