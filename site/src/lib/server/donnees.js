// Lecture des fiches publiées par `proto publier`, au moment du pré-rendu uniquement (code serveur).
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const DOSSIER = resolve(process.env.PROTO_SITE ?? '../donnees/sorties/site');

function lire(chemin) {
	const fichier = resolve(DOSSIER, chemin);
	if (!existsSync(fichier)) {
		throw new Error(`Fichier absent : ${fichier}. Lancer d'abord « proto tout » (ou définir PROTO_SITE).`);
	}
	return JSON.parse(readFileSync(fichier, 'utf-8'));
}

export const lireIndex = () => lire('index.json');
export const lireMeta = () => lire('meta.json');
export const lireFiche = (type, slug) => lire(`${type}/${slug}.json`);

export function listerSlugs(type) {
	const dossier = resolve(DOSSIER, type);
	if (!existsSync(dossier)) return [];
	return readdirSync(dossier)
		.filter((f) => f.endsWith('.json'))
		.map((f) => f.slice(0, -5))
		.sort();
}
