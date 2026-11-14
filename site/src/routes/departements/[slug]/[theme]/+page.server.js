import { entreesThemes, pageTheme } from '#lib/server/territoire.js';

export const entries = () => entreesThemes('departements');
export const load = ({ params }) => ({ d: pageTheme('departements', params.slug, params.theme) });
