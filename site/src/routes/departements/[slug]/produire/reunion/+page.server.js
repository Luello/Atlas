import { entreesTerritoire, noteReunion } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: noteReunion('departements', params.slug) });
