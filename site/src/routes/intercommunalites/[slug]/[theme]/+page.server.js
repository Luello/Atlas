import { entreesThemes, pageTheme } from '#lib/server/territoire.js';

export const entries = () => entreesThemes('intercommunalites');
export const load = ({ params }) => ({ d: pageTheme('intercommunalites', params.slug, params.theme) });
