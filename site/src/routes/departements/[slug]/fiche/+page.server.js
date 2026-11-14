import { entreesTerritoire, ficheImprimable } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: ficheImprimable('departements', params.slug) });
