<script>
	// Coquille de toutes les pages d'un territoire : qui il est, et où aller. Quatre espaces : Carte (l'accueil, avec
	// le portrait dans son panneau), Thèmes (rangés par familles), Comparer, Produire. Sur l'accueil, la carte prend
	// toute la largeur et les quatre espaces passent en onglets ; ailleurs, sur ordinateur, le plan complet reste
	// visible ; sur téléphone, quatre onglets et, dans un thème, la liste des thèmes par famille.
	// Le sélecteur d'échelle garde la rubrique : du logement de la commune au logement de son intercommunalité.
	import { afterNavigate, goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { page } from '$app/state';
	import { onMount } from 'svelte';
	import { lienCentreTheme, lienComparaison, lienComparer, lienFiche, lienProduire, lienSources, lienTerritoire, lienTheme, lienThemes } from '../liens.js';
	import { dateLongue } from '../texte.js';
	import FilAriane from './FilAriane.svelte';

	let { t, children } = $props();
	const c = $derived(t.cartouche);
	const accueil = $derived(lienTerritoire(t.type, t.slug));
	// Les liens pré-rendus sont relatifs : la page courante se lit dans la route, pas dans l'adresse.
	const route = $derived(page.route.id ?? '');
	const estPortrait = $derived(route.endsWith('[slug]'));
	const espace = $derived(
		route.endsWith('[theme]') || route.endsWith('/themes') ? 'themes' : route.endsWith('/comparaison') ? 'comparer'
			: route.endsWith('/fiche') || route.endsWith('/sources') || route.includes('/produire') ? 'produire' : 'portrait'
	);
	// Familles de thèmes, dans l'ordre des dimensions d'analyse ; un thème sans famille reste à la fin.
	const familles = $derived.by(() => {
		const m = new Map();
		for (const x of t.themes.filter((y) => y.disponible)) {
			const f = x.famille ?? 'Autres thèmes';
			if (!m.has(f)) m.set(f, []);
			m.get(f).push(x);
		}
		return [...m].map(([nom, themes]) => ({ nom, themes }));
	});
	// Même rubrique à une autre échelle : thème, fiche à imprimer, sources ; sinon le portrait.
	const depSlug = $derived(t.fil.find((e) => e.niveau === 'departement')?.slug ?? null);
	function memeRubrique(niveau, slug) {
		if (!slug) return undefined; // pas de fiche à cette échelle : l'échelle n'est pas proposée
		if (route.endsWith('/themes')) return lienThemes(niveau, slug);
		if (espace === 'themes') return lienTheme(niveau, slug, page.params.theme);
		if (route.endsWith('/fiche')) return lienFiche(niveau, slug);
		if (route.endsWith('/sources')) return lienSources(niveau, slug);
		if (route.endsWith('/reunion')) return lienProduire(niveau, slug, 'reunion');
		if (route.endsWith('/subvention')) return lienProduire(niveau, slug, 'subvention');
		if (route.endsWith('/produire')) return lienProduire(niveau, slug);
		return lienTerritoire(niveau, slug);
	}
	const echelles = $derived(
		[
			t.type === 'commune' ? { nom: 'Commune', href: null } : null,
			t.type === 'commune' && t.epci ? { nom: 'Intercommunalité', href: memeRubrique('epci', t.epci.slug) } : null,
			t.type === 'epci' ? { nom: 'Intercommunalité', href: null } : null,
			t.type === 'departement' ? { nom: 'Département', href: null } : { nom: 'Département', href: memeRubrique('departement', depSlug) }
		].filter((e) => e && (e.href || e.href === null))
	);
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

<div class="terr" class:terr--carte={estPortrait}>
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
					<span class="terr__accessoire">Code officiel <b class="num">{t.code}</b></span>
					{#if c.codes_postaux?.length}<span class="terr__accessoire">{c.codes_postaux.length > 1 ? 'Codes postaux' : 'Code postal'} <b class="num">{c.codes_postaux.join(', ')}</b></span>{/if}
					{#if t.epci}<span><a href={lienTerritoire('epci', t.epci.slug)}>{t.epci.nom}</a></span>{/if}
					{#if c.niveau_densite}<span class="terr__accessoire">{c.niveau_densite}</span>{/if}
				{:else if t.type === 'departement'}
					<span><b class="num">{c.nb_communes}</b> communes</span>
					<span><b class="num">{c.nb_epci}</b> intercommunalités</span>
					<span class="terr__accessoire">Code <b class="num">{t.code}</b></span>
				{:else}
					<span><b class="num">{c.nb_communes}</b> communes</span>
					<span class="terr__accessoire">SIREN <b class="num">{t.code}</b></span>
				{/if}
			</p>
			{#if estPortrait && c.anciennes?.length}
				<p class="legende">
					{c.anciennes.length > 1 ? 'Anciennes communes' : 'Ancienne commune'} :
					{c.anciennes.map((a) => `${a.nom} (${a.type})`).join(', ')}
				</p>
			{/if}
		</div>
		<div class="terr__droite">
			{#if echelles.length > 1}
				<nav class="at-vues terr__echelles" aria-label="Voir la même rubrique à une autre échelle">
					{#each echelles as e (e.nom)}{#if e.href}<a href={e.href}>{e.nom}</a>{:else}<span aria-current="page">{e.nom}</span>{/if}{/each}
				</nav>
			{/if}
			{#if c.mise_a_jour}<p class="legende terr__maj">Données du {dateLongue(c.mise_a_jour)}</p>{/if}
		</div>
	</header>

	<div class="terr__corps">
		<nav class="terr__nav" aria-label="Rubriques de {t.nom}">
			<div class="terr__onglets" bind:this={ruban}>
				<a href={accueil} aria-current={espace === 'portrait' ? 'page' : undefined}>Carte</a>
				<a href={lienThemes(t.type, t.slug)} aria-current={espace === 'themes' ? 'page' : undefined}>Thèmes</a>
				<a href={t.type === 'commune' ? lienComparaison(t.slug) : lienComparer([t.code])} aria-current={espace === 'comparer' ? 'page' : undefined}>Comparer</a>
				<a href={lienProduire(t.type, t.slug)} aria-current={espace === 'produire' ? 'page' : undefined}>Produire</a>
			</div>
			{#if espace === 'themes'}
				<label class="terr__choix-theme">
					<span class="sr-only">Thème</span>
					<select value={page.params.theme ?? ''} onchange={(ev) => ev.currentTarget.value && goto(lienTheme(t.type, t.slug, ev.currentTarget.value))}>
						{#if !page.params.theme}<option value="">Choisir un thème</option>{/if}
						{#each familles as f (f.nom)}
							<optgroup label={f.nom}>{#each f.themes as x (x.slug)}<option value={x.slug}>{x.theme}</option>{/each}</optgroup>
						{/each}
					</select>
				</label>
			{/if}
			<div class="at-sommaire terr__plan">
				<a href={accueil} aria-current={estPortrait ? 'page' : undefined}>Carte</a>
				<p class="terr__groupe">Thèmes</p>
				<a href={lienThemes(t.type, t.slug)} aria-current={route.endsWith('/themes') ? 'page' : undefined}>Vue d'ensemble</a>
				{#each familles as f (f.nom)}
					<p class="terr__famille">{f.nom}</p>
					{#each f.themes as x (x.slug)}
						<a class="terr__theme" href={lienTheme(t.type, t.slug, x.slug)} aria-current={page.params.theme === x.slug ? 'page' : undefined}>
							{x.theme}
							{#if x.attention}<span class="pastille" title="{x.attention} point{x.attention > 1 ? 's' : ''} d'attention"><span class="sr-only">, {x.attention} point{x.attention > 1 ? 's' : ''} d'attention</span><span aria-hidden="true">{x.attention}</span></span>{/if}
						</a>
					{/each}
				{/each}
				<p class="terr__groupe">Comparer</p>
				{#if t.type === 'commune'}
					<a href={lienComparaison(t.slug)} aria-current={route.endsWith('/comparaison') ? 'page' : undefined}>Aux communes semblables</a>
				{/if}
				<a href={lienComparer([t.code])}>Avec d'autres territoires</a>
				<a href={`${resolve('/lire-le-territoire')}/${t.type === 'commune' ? `?c=${t.code}` : t.type === 'epci' ? `?n=epci&c=${t.code}` : ''}`}>Dans « Lire le territoire »</a>
				<p class="terr__groupe">Produire</p>
				<a href={lienFiche(t.type, t.slug)} aria-current={route.endsWith('/fiche') ? 'page' : undefined}>Fiche à imprimer</a>
				<a href={lienProduire(t.type, t.slug, 'reunion')} aria-current={route.endsWith('/reunion') ? 'page' : undefined}>Note avant une réunion</a>
				<a href={lienProduire(t.type, t.slug, 'subvention')} aria-current={route.endsWith('/subvention') ? 'page' : undefined}>Dossier de subvention</a>
				<a href={lienSources(t.type, t.slug)} aria-current={route.endsWith('/sources') ? 'page' : undefined}>Texte, sources et export</a>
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
