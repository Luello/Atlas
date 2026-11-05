import { lireMeta } from '#lib/server/donnees.js';

export function load() {
	return { meta: lireMeta() };
}
