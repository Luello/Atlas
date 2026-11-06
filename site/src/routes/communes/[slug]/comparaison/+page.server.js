import { entreesTerritoire, pageComparaison } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: pageComparaison('communes', params.slug) });
