import { json } from '@sveltejs/kit';
import { lirePhotosLieux } from '#lib/server/donnees.js';

// Auteur et licence des photos des lieux : demandés à l'ouverture d'un lieu, jamais avec le fond de carte.
export const prerender = true;
export const GET = () => json(lirePhotosLieux() ?? { mentions: {}, licences: [], page: '' });
