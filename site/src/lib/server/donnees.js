// Lecture des fiches publiées par `proto publier`, au moment du pré-rendu uniquement (code serveur).
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const DOSSIER = resolve(process.env.PROTO_SITE ?? '../donnees/sorties/site');
const memoire = new Map();

function lire(chemin) {
	const fichier = resolve(DOSSIER, chemin);
	if (!existsSync(fichier)) {
		throw new Error(`Fichier absent : ${fichier}. Lancer d'abord « proto tout » (ou définir PROTO_SITE).`);
	}
	return JSON.parse(readFileSync(fichier, 'utf-8'));
}

// Fichiers partagés par toutes les pages : lus une seule fois par construction.
function lireUneFois(chemin) {
	if (!memoire.has(chemin)) memoire.set(chemin, lire(chemin));
	return memoire.get(chemin);
}

export const lireIndex = () => lireUneFois('index.json');
export const lireMeta = () => lireUneFois('meta.json');
export const lireCatalogue = () => lireUneFois('catalogue.json');
export const lireRecherche = () => lire('recherche.json');
export const lireFiche = (type, slug) => lire(`${type}/${slug}.json`);
export const lireVues = (type, slug) => lire(`themes/${type}/${slug}.json`);
export const lireVuesDepartement = () => lireUneFois('themes/departement.json');
export const lireIndicateur = (slug) => lire(`indicateurs/${slug}.json`);

export const lireControles = () => lire('controles.json');
export const lireSource = (id) => lire(`sources/${id.toLowerCase()}.json`);
export const lireGlossaire = () => lire('glossaire.json');
export const lireAnalyse = () => lire('analyse.json');
export const lireSerie = (id) => lire(`series/${id}.json`);
export const listerSources = () => listerSlugs('sources');
export const lireFond = () => lireUneFois('cartes/fond.json');
export const lireCouches = () => lireUneFois('cartes/couches.json');
export const lireCouche = (slug) => lire(`cartes/couches/${slug}.json`);
export const lireCoucheUneFois = (slug) => lireUneFois(`cartes/couches/${slug}.json`);
// Lieux clés : absents tant que les bases du patrimoine ne sont pas chargées ; la carte s'en passe alors.
export const lireLieux = () => (existsSync(resolve(DOSSIER, 'cartes/lieux.json')) ? lire('cartes/lieux.json') : null);
export const lirePhotosLieux = () =>
	existsSync(resolve(DOSSIER, 'cartes/photos-lieux.json')) ? lire('cartes/photos-lieux.json') : null;
// Calques géographiques de la carte (relief, occupation du sol, habitants au carreau) : absents sans leurs sources.
export const lireCalques = () => (existsSync(resolve(DOSSIER, 'cartes/calques.json')) ? lire('cartes/calques.json') : []);
export const lireFichierCalque = (nom) => readFileSync(resolve(DOSSIER, `cartes/calques/${nom}`));
export const listerFichiersCalques = () =>
	existsSync(resolve(DOSSIER, 'cartes/calques')) ? readdirSync(resolve(DOSSIER, 'cartes/calques')).sort() : [];
export const lirePhoto = (ref) => readFileSync(resolve(DOSSIER, `photos/${ref}.jpg`));
export const listerPhotos = () =>
	existsSync(resolve(DOSSIER, 'photos')) ? readdirSync(resolve(DOSSIER, 'photos')).filter((f) => f.endsWith('.jpg')).map((f) => f.slice(0, -4)) : [];
// Politiques lues par acteur : absentes tant que le registre des groupements n'est pas chargé.
export const existeActeurs = (dossier, slug) => existsSync(resolve(DOSSIER, `acteurs/${dossier}/${slug}.json`));
export const lireActeurs = (dossier, slug) => lire(`acteurs/${dossier}/${slug}.json`);
export const lireActeursCommun = () =>
	existsSync(resolve(DOSSIER, 'acteurs/commun.json')) ? lire('acteurs/commun.json') : null;
export const lireApercu = (nom) => readFileSync(resolve(DOSSIER, `cartes/apercus/${nom}.svg`), 'utf-8');
export const listerApercus = () =>
	readdirSync(resolve(DOSSIER, 'cartes/apercus'))
		.filter((f) => f.endsWith('.svg'))
		.map((f) => f.slice(0, -4))
		.sort();

export function listerSlugs(type) {
	const dossier = resolve(DOSSIER, type);
	if (!existsSync(dossier)) return [];
	return readdirSync(dossier)
		.filter((f) => f.endsWith('.json'))
		.map((f) => f.slice(0, -5))
		.sort();
}
