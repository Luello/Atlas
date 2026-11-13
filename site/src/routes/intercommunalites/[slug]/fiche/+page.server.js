import { entreesTerritoire, ficheImprimable } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: ficheImprimable('intercommunalites', params.slug) });
