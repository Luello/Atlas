import { entreesTerritoire, noteReunion } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: noteReunion('intercommunalites', params.slug) });
