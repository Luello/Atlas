import { json } from '@sveltejs/kit';
import { lireFond } from '#lib/server/donnees.js';

// Géométrie à part des pages : elle n'est demandée que sur l'explorateur.
export const prerender = true;
export const GET = () => json(lireFond());
