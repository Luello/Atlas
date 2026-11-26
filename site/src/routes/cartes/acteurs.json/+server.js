import { json } from '@sveltejs/kit';
import { lireActeursCarte } from '#lib/server/donnees.js';

// Acteurs et lieux de chaque grand thème (organismes publics, gares), demandés avec le fond, jamais dans la page.
export const prerender = true;
export const GET = () => json(lireActeursCarte());
