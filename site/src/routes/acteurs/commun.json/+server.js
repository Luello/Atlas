import { json } from '@sveltejs/kit';
import { lireActeursCommun } from '#lib/server/donnees.js';

// Ce qui vaut pour tous les territoires du département (rôles, organisations, collectivités et services de l'État) :
// demandé une fois, à la première ouverture de l'onglet « Acteurs ».
export const prerender = true;
export const GET = () => json(lireActeursCommun());
