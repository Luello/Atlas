import { lireCatalogue, lireMeta } from '#lib/server/donnees.js';

export const load = () => ({ catalogue: lireCatalogue(), themes: lireMeta().themes });
