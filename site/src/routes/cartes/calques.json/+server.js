import { json } from '@sveltejs/kit';
import { lireCalques } from '#lib/server/donnees.js';

// Liste des calques géographiques de la carte : demandée une fois, avec le fond.
export const prerender = true;
export const GET = () => json(lireCalques());
