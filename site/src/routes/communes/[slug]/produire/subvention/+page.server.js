import { entreesTerritoire, kitSubvention } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: kitSubvention('communes', params.slug) });
