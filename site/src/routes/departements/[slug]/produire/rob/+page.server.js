import { entreesTerritoire, kitROB } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: kitROB('departements', params.slug) });
