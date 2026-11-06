import { entreesTerritoire, pageSources } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: pageSources('intercommunalites', params.slug) });
