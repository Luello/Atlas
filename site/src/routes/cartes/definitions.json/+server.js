import { json } from '@sveltejs/kit';
import { lireCatalogue, lireCouches } from '#lib/server/donnees.js';

// Définitions et calculs des couches, ouverts à la demande depuis le panneau de la carte d'accueil (« ? »).
export const prerender = true;
export function GET() {
	const fiches = Object.fromEntries(lireCatalogue().map((e) => [e.slug, { definition: e.definition, calcul: e.methode?.calcul ?? null }]));
	const couches = Object.fromEntries(lireCouches().map((c) => [c.slug, { fiche: c.fiche ?? null, methode: c.methode ?? [] }]));
	return json({ fiches, couches });
}
