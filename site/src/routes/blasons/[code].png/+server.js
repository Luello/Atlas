import { lireBlason, listerBlasons } from '#lib/server/donnees.js';

// Blasons des communes (Wikimedia Commons, licences libres, auteur nommé) : servis par le site, aucun appel à un
// service tiers depuis le navigateur du visiteur.
export const prerender = true;
export const entries = () => listerBlasons().map((code) => ({ code }));
export const GET = ({ params }) => new Response(lireBlason(params.code), { headers: { 'content-type': 'image/png' } });
