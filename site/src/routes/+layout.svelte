<script>
	import '#lib/atlas.css';
	import '#lib/site.css';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import Recherche from '#lib/composants/Recherche.svelte';
	// Les deux fichiers latins sont demandés dès l'en-tête, sans attendre la feuille de style.
	import sansLatin from '@fontsource-variable/source-sans-3/files/source-sans-3-latin-wght-normal.woff2?url';
	import serifLatin from '@fontsource-variable/source-serif-4/files/source-serif-4-latin-wght-normal.woff2?url';

	let { children } = $props();
	const NAV = [
		{ href: resolve('/communes') + '/', libelle: 'Territoires', prefixes: ['/communes', '/intercommunalites', '/departements', '/groupes'] },
		{ href: resolve('/lire-le-territoire') + '/', libelle: 'Lire le territoire', prefixes: ['/lire-le-territoire', '/cartes'] },
		{ href: resolve('/indicateurs') + '/', libelle: 'Indicateurs', prefixes: ['/indicateurs'] },
		{ href: resolve('/sources-et-methode') + '/', libelle: 'Sources et méthode', prefixes: ['/sources-et-methode'] }
	];
	// Les liens pré-rendus sont relatifs : la rubrique courante se lit dans la route.
	const courant = (l) => l.prefixes.some((p) => page.route.id?.startsWith(p));
	// « / » amène à la recherche depuis n'importe quelle page, comme sur la maquette.
	function raccourci(ev) {
		const cible = ev.target;
		if (ev.key === '/' && !['INPUT', 'TEXTAREA', 'SELECT'].includes(cible?.tagName) && !cible?.isContentEditable) {
			ev.preventDefault();
			document.getElementById('recherche-entete')?.focus();
		}
	}
</script>

<svelte:head>
	<link rel="preload" as="font" type="font/woff2" crossorigin="anonymous" href={sansLatin} />
	<link rel="preload" as="font" type="font/woff2" crossorigin="anonymous" href={serifLatin} />
</svelte:head>
<svelte:window onkeydown={raccourci} />

<div class="at at-page">
	<a class="evitement" href="#contenu">Aller au contenu</a>
	<header class="at-entete">
		<div class="at-entete__in">
			<a class="at-marque" href={resolve('/')}>
				<span class="at-marque__signe" aria-hidden="true"></span>
				<span class="at-marque__nom">Territoires<span class="at-marque__porteur">Côte-d'Or · prototype du cycle 0</span></span>
			</a>
			<nav class="at-nav" aria-label="Navigation principale">
				{#each NAV as l (l.href)}
					<a href={l.href} aria-current={courant(l) ? 'page' : undefined}>{l.libelle}</a>
				{/each}
			</nav>
			<Recherche ident="recherche-entete" compact />
		</div>
	</header>
	<main id="contenu" tabindex="-1">
		<div class="at-conteneur">
			{@render children()}
		</div>
	</main>
	<footer class="at-pied">
		<div class="at-pied__in">
			<span>Prototype : données publiques réelles, aucune valeur estimée.</span>
			<a href={resolve('/sources-et-methode') + '/'}>Sources, méthode et limites</a>
			<a href={resolve('/sources-et-methode/controles') + '/'}>Contrôles et décisions en attente</a>
			<span>Aucun classement public des communes.</span>
		</div>
	</footer>
</div>

<style>
	main:focus {
		outline: none;
	}
</style>
