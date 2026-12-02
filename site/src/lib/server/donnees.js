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
export const lireBlason = (code) => readFileSync(resolve(DOSSIER, `blasons/${code}.png`));
export const listerBlasons = () =>
	existsSync(resolve(DOSSIER, 'blasons')) ? readdirSync(resolve(DOSSIER, 'blasons')).filter((f) => f.endsWith('.png')).map((f) => f.slice(0, -4)) : [];
export const listerPhotos = () =>
	existsSync(resolve(DOSSIER, 'photos')) ? readdirSync(resolve(DOSSIER, 'photos')).filter((f) => f.endsWith('.jpg')).map((f) => f.slice(0, -4)) : [];
// Politiques lues par acteur : absentes tant que le registre des groupements n'est pas chargé.
export const existeActeurs = (dossier, slug) => existsSync(resolve(DOSSIER, `acteurs/${dossier}/${slug}.json`));
export const lireActeurs = (dossier, slug) => lire(`acteurs/${dossier}/${slug}.json`);
// Carte tactique d'un territoire (onglet « Territoire ») : planches, acteurs placés, lieux, liens et calendrier.
export const existeTactique = (dossier, slug) => existsSync(resolve(DOSSIER, `tactique/${dossier}/${slug}.json`));
export const lireTactique = (dossier, slug) => lire(`tactique/${dossier}/${slug}.json`);
export const lireActeursCommun = () =>
	existsSync(resolve(DOSSIER, 'acteurs/commun.json')) ? lire('acteurs/commun.json') : null;
// Acteurs et lieux de chaque grand thème posés sur la carte d'accueil (registre contenus/acteurs-carte.yaml) :
// positions des organismes et des gares, employeurs par thème, fiches détaillées par commune.
export const lireActeursCarte = () => (existsSync(resolve(DOSSIER, 'cartes/acteurs.json')) ? lire('cartes/acteurs.json') : null);
export const lireEmployeursCarte = (theme) => lire(`cartes/employeurs/${theme}.json`);
export const lireDetailActeurs = (cle) => lire(`cartes/acteurs/${cle}.json`);
// Plan sous la commune (BD TOPO) : découpage et nomenclatures, grands axes, carreaux de 10 km ; absent sans la source.
export const lirePlan = () => (existsSync(resolve(DOSSIER, 'cartes/plan.json')) ? lire('cartes/plan.json') : null);
export const lireMorceauPlan = (cle) => lire(`cartes/plan/${cle}.json`);
// Questions de chaque grand thème (registre contenus/sous-themes.yaml), publiées avec la carte.
export const lireQuestions = () => (existsSync(resolve(DOSSIER, 'cartes/questions.json')) ? lireUneFois('cartes/questions.json') : null);
// Qui exerce chaque compétence, commune par commune (mode « qui tient la compétence » de la carte d'accueil).
export const existeCompetences = () => existsSync(resolve(DOSSIER, 'cartes/competences.json'));
export const lireCompetences = () => (existeCompetences() ? lireUneFois('cartes/competences.json') : null);
export const lireSerieCarte = (id) => (existsSync(resolve(DOSSIER, `series/${id}.json`)) ? lireUneFois(`series/${id}.json`) : null);
export const lireApercu = (nom) => readFileSync(resolve(DOSSIER, `cartes/apercus/${nom}.svg`), 'utf-8');
// Sans contours des communes (S002 non acquise, par exemple en intégration continue), aucun aperçu n'est produit.
export const listerApercus = () =>
	existsSync(resolve(DOSSIER, 'cartes/apercus'))
		? readdirSync(resolve(DOSSIER, 'cartes/apercus'))
				.filter((f) => f.endsWith('.svg'))
				.map((f) => f.slice(0, -4))
				.sort()
		: [];

export function listerSlugs(type) {
	const dossier = resolve(DOSSIER, type);
	if (!existsSync(dossier)) return [];
	return readdirSync(dossier)
		.filter((f) => f.endsWith('.json'))
		.map((f) => f.slice(0, -5))
		.sort();
}
