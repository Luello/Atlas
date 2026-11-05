<script>
	import '#lib/atlas.css';
	import '#lib/site.css';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	// Les deux fichiers latins sont demandés dès l'en-tête, sans attendre la feuille de style.
	import sansLatin from '@fontsource-variable/source-sans-3/files/source-sans-3-latin-wght-normal.woff2?url';
	import serifLatin from '@fontsource-variable/source-serif-4/files/source-serif-4-latin-wght-normal.woff2?url';

	let { children } = $props();
	const NAV = [
		{ href: resolve('/'), libelle: 'Accueil' },
		{ href: resolve('/communes'), libelle: 'Toutes les communes' },
		{ href: resolve('/sources-et-methode'), libelle: 'Sources et méthode' }
	];
	const courant = (href) => page.url.pathname === href || page.url.pathname === href + '/';
</script>

<svelte:head>
	<link rel="preload" as="font" type="font/woff2" crossorigin="anonymous" href={sansLatin} />
	<link rel="preload" as="font" type="font/woff2" crossorigin="anonymous" href={serifLatin} />
</svelte:head>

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
					<a href={l.href} aria-current={courant(l.href) ? 'page' : undefined}>{l.libelle}</a>
				{/each}
			</nav>
		</div>
	</header>
	<main id="contenu" tabindex="-1">
		<div class="at-conteneur">
			<p class="at-bandeau bandeau-proto">
				<svg aria-hidden="true" viewBox="0 0 24 24"><circle cx="12" cy="12" r="9" /><path d="M12 11v6M12 7.5v.5" /></svg>
				<span
					>Prototype : la géographie et les populations sont réelles ; une valeur « pas encore disponible »
					signifie que la source n'a pas encore été téléchargée et vérifiée. Aucune valeur n'est estimée.</span
				>
			</p>
			{@render children()}
		</div>
	</main>
	<footer class="at-pied">
		<div class="at-pied__in">
			<span>Données publiques ouvertes, sous Licence Ouverte 2.0 sauf mention contraire.</span>
			<a href={resolve('/sources-et-methode')}>Sources, méthode et limites</a>
			<span>Aucun classement public des communes.</span>
		</div>
	</footer>
</div>

<style>
	.bandeau-proto {
		margin: 16px 0 0;
	}
	main:focus {
		outline: none;
	}
</style>
