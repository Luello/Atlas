import { lireGlossaire } from '#lib/server/donnees.js';

export const load = () => ({ termes: lireGlossaire() });
