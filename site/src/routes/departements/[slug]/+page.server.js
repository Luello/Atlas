import { accueil, entreesTerritoire } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: accueil('departements', params.slug) });
