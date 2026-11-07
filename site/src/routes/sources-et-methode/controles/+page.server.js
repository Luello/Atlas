import { lireControles } from '#lib/server/donnees.js';

export const load = () => ({ c: lireControles() });
