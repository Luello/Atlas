import { entreesTerritoire, kitSubvention } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: kitSubvention('intercommunalites', params.slug) });
