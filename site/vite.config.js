import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// Publication en ligne (GitHub Pages) : trois réglages par variables d'environnement. Sans elles, la construction
// reste celle du prototype, mesurée pour H2.
// - SITE_BASE : préfixe des adresses quand le site n'est pas à la racine du domaine (« /Atlas » sur GitHub Pages) ;
// - SITE_STYLES_EXTERNES=oui : feuilles de style communes plutôt que recopiées dans chaque page (les copies pesaient
//   0,9 Go dans la construction du 16 novembre ; GitHub Pages limite un site à 1 Go) ;
// - SITE_SORTIE : dossier de sortie (`build` par défaut).
// Intégration continue : SITE_DONNEES_PARTIELLES=oui, car seuls le référentiel et les contours (S001, S002) y sont
// acquis ; les routes des fichiers des autres sources (photos, blasons, acteurs…) ne sont alors jamais atteintes.
const base = process.env.SITE_BASE ?? '';
const stylesExternes = process.env.SITE_STYLES_EXTERNES === 'oui';
const sortie = process.env.SITE_SORTIE ?? 'build';
const donneesPartielles = process.env.SITE_DONNEES_PARTIELLES === 'oui';

// SvelteKit 3 : la configuration passe par le greffon Vite (svelte.config.js n'existe plus).
export default defineConfig({
	plugins: [
		sveltekit({
			// Site entièrement pré-rendu : chaque fiche est un fichier HTML, sans serveur (ADR-06).
			adapter: adapter({ pages: sortie, assets: sortie, strict: true }),
			paths: { base },
			prerender: {
				// Toute fiche manquante ou tout lien cassé fait échouer la construction.
				handleHttpError: 'fail',
				handleMissingId: 'fail',
				// Route jamais atteinte par le parcours des liens : échec, sauf sur données partielles.
				handleUnseenRoutes: donneesPartielles ? 'warn' : 'fail'
			},
			// CSS commun intégré au HTML : plus de feuille bloquante, le premier affichage n'attend plus le réseau (H2).
			inlineStyleThreshold: stylesExternes ? 0 : 50000,
			// Site statique sans déploiement continu : pas d'interrogation périodique de version.
			version: { pollInterval: 0 }
		})
	],
	// En développement, ne pas surveiller les 18 000 pages déjà construites : leur parcours bloquait le serveur.
	server: { watch: { ignored: ['**/build/**', '**/build-*/**'] } }
});
