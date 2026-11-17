import { listerFichiersCalques, lireFichierCalque } from '#lib/server/donnees.js';

// Images et carreaux des calques : servis par le site, aucun appel à un service tiers depuis le navigateur.
const TYPES = { png: 'image/png', json: 'application/json' };
export const prerender = true;
export const entries = () => listerFichiersCalques().map((nom) => ({ nom }));
export const GET = ({ params }) =>
	new Response(lireFichierCalque(params.nom), { headers: { 'content-type': TYPES[params.nom.split('.').pop()] ?? 'application/octet-stream' } });
