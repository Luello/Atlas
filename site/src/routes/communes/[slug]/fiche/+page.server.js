import { entreesTerritoire, ficheImprimable } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: ficheImprimable('communes', params.slug) });
