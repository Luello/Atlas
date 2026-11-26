import { json } from '@sveltejs/kit';
import { lireEmployeursCarte, listerSlugs } from '#lib/server/donnees.js';

// Établissements employeurs d'un thème, demandés à l'ouverture du thème sur la carte d'accueil.
export const prerender = true;
export const entries = () => listerSlugs('cartes/employeurs').map((theme) => ({ theme }));
export const GET = ({ params }) => json(lireEmployeursCarte(params.theme));
