import { json } from '@sveltejs/kit';
import { lireLieux } from '#lib/server/donnees.js';

// Lieux clés de la carte d'accueil (monuments protégés, musées de France) : demandés avec le fond, jamais dans la page.
export const prerender = true;
export const GET = () => json(lireLieux() ?? { colonnes: [], lieux: [], sources: [], bilan: {} });
