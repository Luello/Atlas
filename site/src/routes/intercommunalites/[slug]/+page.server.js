import { accueil, entreesTerritoire } from '#lib/server/territoire.js';

export const entries = () => entreesTerritoire('intercommunalites');
export const load = ({ params }) => ({ d: accueil('intercommunalites', params.slug) });
