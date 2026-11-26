import { json } from '@sveltejs/kit';
import { lireCompetences } from '#lib/server/donnees.js';

// Qui exerce chaque compétence, commune par commune : demandé quand le visiteur ouvre le mode « qui tient la compétence ».
export const prerender = true;
export const GET = () => json(lireCompetences() ?? { communes: [], porteurs: [], politiques: [] });
