import { lireApercu, listerApercus } from '#lib/server/donnees.js';

export const prerender = true;
export const entries = () => listerApercus().map((nom) => ({ nom }));
export const GET = ({ params }) =>
	new Response(lireApercu(params.nom), { headers: { 'content-type': 'image/svg+xml' } });
