import { json } from '@sveltejs/kit';
import { lireRecherche } from '#lib/server/donnees.js';

// Index de recherche, à part des pages : il n'est demandé qu'à la première utilisation du champ.
export const prerender = true;
export const GET = () => json(lireRecherche());
