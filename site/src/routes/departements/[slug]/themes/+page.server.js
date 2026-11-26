import { accueil, entreesTerritoire } from '#lib/server/territoire.js';

// Vue d'ensemble des thèmes (onglet « Thèmes ») : ce qui était sous la carte, que la page « Carte » ne montre plus
// (demande de T du 19 novembre : la carte seule, sans rien dessous).
export const entries = () => entreesTerritoire('departements');
export const load = ({ params }) => ({ d: accueil('departements', params.slug) });
