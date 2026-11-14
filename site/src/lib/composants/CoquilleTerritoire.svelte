<script>
	// Coquille de toutes les pages d'un territoire : qui il est, et où aller. Le sommaire reste visible sur
	// ordinateur ; sur téléphone il devient un ruban défilant, sans menu à ouvrir.
	import { afterNavigate } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import { lienCentreTheme, lienComparaison, lienComparer, lienFiche, lienSources, lienTerritoire, lienTheme } from '../liens.js';
	import { dateLongue } from '../texte.js';
	import FilAriane from './FilAriane.svelte';

	let { t, children } = $props();
	const c = $derived(t.cartouche);
	const accueil = $derived(lienTerritoire(t.type, t.slug));
	// Les liens pré-rendus sont relatifs : la page courante se lit dans la route, pas dans l'adresse.
	const route = $derived(page.route.id ?? '');
	const estPortrait = $derived(route.endsWith('[slug]'));
	const disponibles = $derived(t.themes.filter((x) => x.disponible));
	const aVenir = $derived(t.themes.filter((x) => !x.disponible));
	let ruban = $state();
	let depuis = $state(null);
	onMount(() => {
		depuis = new URLSearchParams(location.search).get('depuis');
	});
	// Sur le ruban, la rubrique courante reste visible après chaque navigation.
	afterNavigate(() => {
		ruban?.querySelector('[aria-current]')?.scrollIntoView({ block: 'nearest', inline: 'center' });
	});
</script>

<div class="terr">
	{#if depuis}
		<p class="at-bandeau terr__depuis" role="status">
			{depuis} est une ancienne commune, aujourd'hui rattachée à {t.nom}. Les chiffres portent sur la commune actuelle.
		</p>
	{/if}
	<FilAriane fil={t.fil} />
	<header class="terr__tete">
		<div class="terr__identite">
			<p class="surtitre">{c.surtitre}</p>
			{#if estPortrait}<h1 class="serif terr__nom">{t.nom}</h1>{:else}<p class="serif terr__nom terr__nom--court"><a href={accueil}>{t.nom}</a></p>{/if}
			<p class="at-cartouche__meta">
				<span><b class="num">{c.population_texte}</b> habitants</span>
				{#if t.type === 'commune'}
					<span>Code officiel <b class="num">{t.code}</b></span>
					{#if c.codes_postaux?.length}<span>{c.codes_postaux.length > 1 ? 'Codes postaux' : 'Code postal'} <b class="num">{c.codes_postaux.join(', ')}</b></span>{/if}
					{#if t.epci}<span><a href={lienTerritoire('epci', t.epci.slug)}>{t.epci.nom}</a></span>{/if}
					{#if c.niveau_densite}<span>{c.niveau_densite}</span>{/if}
				{:else if t.type === 'departement'}
					<span><b class="num">{c.nb_communes}</b> communes</span>
					<span><b class="num">{c.nb_epci}</b> intercommunalités</span>
					<span>Code <b class="num">{t.code}</b></span>
				{:else}
					<span><b class="num">{c.nb_communes}</b> communes</span>
					<span>SIREN <b class="num">{t.code}</b></span>
				{/if}
			</p>
			{#if estPortrait && c.anciennes?.length}
				<p class="legende">
					{c.anciennes.length > 1 ? 'Anciennes communes' : 'Ancienne commune'} :
					{c.anciennes.map((a) => `${a.nom} (${a.type})`).join(', ')}
				</p>
			{/if}
		</div>
		{#if c.mise_a_jour}<p class="legende terr__maj">Données du {dateLongue(c.mise_a_jour)}</p>{/if}
	</header>

	<div class="terr__corps">
		<nav class="terr__nav" aria-label="Rubriques de {t.nom}">
			<div class="at-sommaire" bind:this={ruban}>
				<a href={accueil} aria-current={estPortrait ? 'page' : undefined}>Portrait</a>
				<p class="terr__groupe">Thèmes</p>
				{#each disponibles as x (x.slug)}
					<a href={lienTheme(t.type, t.slug, x.slug)} aria-current={page.params.theme === x.slug ? 'page' : undefined}>
						{x.theme}
						{#if x.attention}<span class="pastille" title="{x.attention} point{x.attention > 1 ? 's' : ''} d'attention"><span class="sr-only">, {x.attention} point{x.attention > 1 ? 's' : ''} d'attention</span><span aria-hidden="true">{x.attention}</span></span>{/if}
					</a>
				{/each}
				<p class="terr__groupe">Outils</p>
				{#if t.type === 'commune'}
					<a href={lienComparaison(t.slug)} aria-current={route.endsWith('/comparaison') ? 'page' : undefined}>Comparaison</a>
				{/if}
				<a href={lienSources(t.type, t.slug)} aria-current={route.endsWith('/sources') ? 'page' : undefined}>Sources et export</a>
				<a href={lienFiche(t.type, t.slug)} aria-current={route.endsWith('/fiche') ? 'page' : undefined}>Fiche à imprimer</a>
				<a href={lienComparer([t.code])}>Comparer avec d'autres</a>
			</div>
			<details class="terr__avenir">
				<summary>{aVenir.length} thèmes à venir</summary>
				<ul>
					{#each aVenir as x (x.slug)}<li><a href={lienCentreTheme(x.slug)}>{x.theme}</a></li>{/each}
				</ul>
			</details>
			<a class="terr__autre" href={resolve('/communes')}>Changer de territoire</a>
		</nav>
		<div class="terr__contenu">
			{@render children()}
		</div>
	</div>
</div>
