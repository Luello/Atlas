import { entreesTerritoire, portrait } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: portrait('intercommunalites', params.slug) });
