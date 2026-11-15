import { entreesTerritoire, kitROB } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: kitROB('intercommunalites', params.slug) });
