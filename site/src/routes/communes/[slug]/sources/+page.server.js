import { entreesTerritoire, pageSources } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: pageSources('communes', params.slug) });
