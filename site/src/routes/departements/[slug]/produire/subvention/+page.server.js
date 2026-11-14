import { entreesTerritoire, kitSubvention } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: kitSubvention('departements', params.slug) });
