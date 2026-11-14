import { listerSources, lireMeta, lireSource } from '#lib/server/donnees.js';

export const entries = () => listerSources().map((id) => ({ id }));
export function load({ params }) {
	const meta = lireMeta();
	return { s: lireSource(params.id), themes: Object.fromEntries(meta.themes.map((t) => [t.slug, t.theme])) };
}
