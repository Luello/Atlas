import { entreesThemes, pageTheme } from '#lib/server/territoire.js';

export const entries = () => entreesThemes('communes');
export const load = ({ params }) => ({ d: pageTheme('communes', params.slug, params.theme) });
