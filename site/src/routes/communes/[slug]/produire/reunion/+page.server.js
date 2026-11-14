import { entreesTerritoire, noteReunion } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: noteReunion('communes', params.slug) });
