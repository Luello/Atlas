import { coquille } from '#lib/server/territoire.js';

export const load = ({ params }) => coquille('departements', params.slug);
