import { entreesTerritoire, portrait } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: portrait('departements', params.slug) });
