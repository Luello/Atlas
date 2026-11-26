import { json } from '@sveltejs/kit';
import { lireMorceauPlan, listerSlugs } from '#lib/server/donnees.js';

// Grands axes du département (« axes ») ou carreau de 10 km du plan, demandé quand la carte s'en approche.
export const prerender = true;
export const entries = () => listerSlugs('cartes/plan').map((cle) => ({ cle }));
export const GET = ({ params }) => json(lireMorceauPlan(params.cle));
