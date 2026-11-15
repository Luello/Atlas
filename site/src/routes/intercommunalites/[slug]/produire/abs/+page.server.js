import { entreesTerritoire, kitABS } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: kitABS('intercommunalites', params.slug) });
