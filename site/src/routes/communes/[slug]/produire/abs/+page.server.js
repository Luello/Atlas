import { entreesTerritoire, kitABS } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: kitABS('communes', params.slug) });
