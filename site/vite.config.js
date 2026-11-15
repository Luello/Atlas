import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vite';

// SvelteKit 3 : la configuration passe par le greffon Vite (svelte.config.js n'existe plus).
export default defineConfig({
	plugins: [
		sveltekit({
			// Site entièrement pré-rendu : chaque fiche est un fichier HTML, sans serveur (ADR-06).
			adapter: adapter({ pages: 'build', assets: 'build', strict: true }),
			prerender: {
				// Toute fiche manquante ou tout lien cassé fait échouer la construction.
				handleHttpError: 'fail',
				handleMissingId: 'fail'
			},
			// CSS commun intégré au HTML : plus de feuille bloquante, le premier affichage n'attend plus le réseau (H2).
			inlineStyleThreshold: 50000,
			// Site statique sans déploiement continu : pas d'interrogation périodique de version.
			version: { pollInterval: 0 }
		})
	],
	// En développement, ne pas surveiller les 18 000 pages déjà construites : leur parcours bloquait le serveur.
	server: { watch: { ignored: ['**/build/**'] } }
});
