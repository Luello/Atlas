import { entreesTerritoire, portrait } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('communes');
export const load = ({ params }) => ({ d: portrait('communes', params.slug) });
