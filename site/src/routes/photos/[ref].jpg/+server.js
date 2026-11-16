import { lirePhoto, listerPhotos } from '#lib/server/donnees.js';

// Photos des lieux clés (Wikimedia Commons, licences libres) : servies par le site, aucun appel à un service tiers
// depuis le navigateur du visiteur.
export const prerender = true;
export const entries = () => listerPhotos().map((ref) => ({ ref }));
export const GET = ({ params }) => new Response(lirePhoto(params.ref), { headers: { 'content-type': 'image/jpeg' } });
