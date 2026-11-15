// Mesure H2 : poids du site construit et poids transféré d'une fiche (compression gzip, comme un serveur courant).
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
// Chemins en barres obliques sur tous les systèmes : sous Windows, path.join produirait des « \ »
// et les filtres « /communes/ » ci-dessous ne trouveraient aucune fiche.
import { posix } from 'node:path';
import { gzipSync } from 'node:zlib';

const { join, relative } = posix;

const RACINE = 'build';
const fichiers = [];
(function parcourir(d) {
	for (const f of readdirSync(d)) {
		const p = join(d, f);
		statSync(p).isDirectory() ? parcourir(p) : fichiers.push(p);
	}
})(RACINE);

const taille = (p) => statSync(p).size;
const gz = (p) => gzipSync(readFileSync(p), { level: 6 }).length;
const ko = (n) => Math.round(n / 102.4) / 10;
const somme = (l, f) => l.reduce((n, p) => n + f(p), 0);

const html = fichiers.filter((p) => p.endsWith('.html'));
const fiches = html.filter((p) => /\/communes\/[^/]+\/index\.html$/.test(p));
const donnees = fichiers.filter((p) => p.endsWith('__data.json'));
const js = fichiers.filter((p) => p.endsWith('.js'));
const css = fichiers.filter((p) => p.endsWith('.css'));
const polices = fichiers.filter((p) => p.endsWith('.woff2'));
const policesLatines = polices.filter((p) => /-latin-wght-normal/.test(p));

// Ressources réellement demandées par une fiche : le HTML, ses modulepreload et feuilles de style, les polices latines.
function chargement(page) {
	const texte = readFileSync(page, 'utf-8');
	const refs = [...texte.matchAll(/(?:href|src)="([^"]+\.(?:js|css))"/g)].map((m) => m[1]);
	const chemins = [...new Set(refs)].map((r) => join(page, '..', r));
	const imports = [...texte.matchAll(/import\("([^"]+\.js)"\)/g)].map((m) => join(page, '..', m[1]));
	const tous = [...new Set([...chemins, ...imports])].filter((p) => fichiers.includes(p));
	return { html: gz(page), ressources: somme(tous, gz), polices: somme(policesLatines, taille), nb: tous.length };
}

const parTaille = [...fiches].sort((a, b) => taille(b) - taille(a));
// Feuilles de style liées qui bloquent le premier affichage (les autres sont intégrées à la page). Au-delà du seuil
// d'intégration de vite.config.js, la feuille commune redevient un fichier à part : le LCP passe de 2,2 à 3,7 s (H2).
const bloquantes = (page) =>
	[...readFileSync(page, 'utf-8').matchAll(/<link[^>]*rel="stylesheet"[^>]*>/g)]
		.map((m) => m[0])
		.filter((l) => !/\sdisabled[\s>]/.test(l))
		.map((l) => relative(RACINE, join(page, '..', l.match(/href="([^"]+)"/)?.[1] ?? '')));
const pageType = fiches.find((p) => p.includes('21425-montbard')) ?? fiches[0];
const type = chargement(pageType);
const lourde = chargement(parTaille[0]);
const mesure = {
	pages_html: html.length,
	fiches_communes: fiches.length,
	total_ko: ko(somme(fichiers, taille)),
	html_total_ko: ko(somme(html, taille)),
	donnees_navigation_ko: ko(somme(donnees, taille)),
	polices_toutes_ko: ko(somme(polices, taille)),
	js_ko_gzip: ko(somme(js, gz)),
	css_ko_gzip: ko(somme(css, gz)),
	fiche_mediane_html_ko_gzip: ko(gz(parTaille[Math.floor(parTaille.length / 2)])),
	fiche_type: {
		page: 'communes/21425-montbard',
		html_ko_gzip: ko(type.html),
		js_css_ko_gzip: ko(type.ressources),
		polices_latines_ko: ko(type.polices),
		premier_chargement_ko: ko(type.html + type.ressources + type.polices),
		feuilles_bloquantes: bloquantes(pageType)
	},
	fiche_la_plus_lourde: { page: relative(RACINE, parTaille[0]), premier_chargement_ko: ko(lourde.html + lourde.ressources + lourde.polices) }
};
writeFileSync('mesure.json', JSON.stringify(mesure, null, 2) + '\n');
console.log(JSON.stringify(mesure, null, 2));
if (mesure.fiche_type.feuilles_bloquantes.length) {
	console.error(`Feuille de style bloquante sur la fiche type : ${mesure.fiche_type.feuilles_bloquantes.join(', ')}.`);
	console.error("Alléger la feuille commune (styles propres à une page dans src/lib/styles/) pour qu'elle soit intégrée.");
	process.exitCode = 1;
}
