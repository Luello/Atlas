import { entreesTerritoire, pageSources } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: pageSources('departements', params.slug) });
