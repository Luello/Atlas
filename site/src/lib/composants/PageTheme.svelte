<script>
	import { lienCarte, lienCentreTheme, lienTerritoire, lienTheme } from '../liens.js';
	import CarteIndicateur from './CarteIndicateur.svelte';
	import PointsSignales from './PointsSignales.svelte';
	import Vue from './Vue.svelte';

	let { t, d } = $props();
	const aPoints = $derived(d.points && (d.points.attention.length || d.points.forts.length));
	const avecValeur = $derived(d.vues.filter((v) => v.type !== 'etat'));
	const echelles = $derived([
		...(t.type === 'commune' ? [{ nom: t.nom, href: null }] : []),
		...(t.type === 'commune' && t.epci ? [{ nom: 'Son intercommunalité', href: lienTheme('epci', t.epci.slug, d.theme.slug) }] : []),
		...(t.type === 'epci' ? [{ nom: t.nom, href: null }] : []),
		{ nom: d.departement.nom, href: t.type === 'departement' ? null : lienCentreTheme(d.theme.slug) }
	]);
</script>

<svelte:head>
	<title>{d.theme.theme} · {t.nom} · Territoires (prototype)</title>
	<meta name="description" content="{d.theme.theme} à {t.nom} : {d.theme.question}" />
</svelte:head>

<header class="page-tete">
	<div>
		<h1 class="serif">{d.theme.theme}</h1>
		<p class="chapo">{d.theme.question}</p>
	</div>
	<nav class="at-vues echelles" aria-label="Voir ce thème à une autre échelle">
		{#each echelles as e (e.nom)}
			{#if e.href}<a href={e.href}>{e.nom}</a>{:else}<span aria-current="page">{e.nom}</span>{/if}
		{/each}
	</nav>
</header>

{#if aPoints}
	<section class="bloc" aria-labelledby="titre-points"><h2 id="titre-points" class="sr-only">Points signalés</h2><PointsSignales points={d.points} groupe={t.groupe} /></section>
{/if}

{#if d.blocs.length}
	<section class="bloc" aria-labelledby="titre-chiffres">
		<h2 id="titre-chiffres">Les chiffres clés</h2>
		<div class="grille-indic">
			{#each d.blocs as b (b.id)}<CarteIndicateur bloc={b} territoire={t.nom} miseAJour={t.cartouche.mise_a_jour} />{/each}
		</div>
	</section>
{/if}

{#if d.vues.length}
	<section class="bloc" aria-labelledby="titre-detail">
		<h2 id="titre-detail">En détail</h2>
		{#if avecValeur.length > 3}
			<nav aria-label="Dans cette page">
				<ul class="dans-page">
					{#each d.vues as v (v.id)}<li><a class="at-puce" href="#vue-{v.id}">{v.titre}</a></li>{/each}
				</ul>
			</nav>
		{/if}
		<div class="vues">
			{#each d.vues as v (v.id)}<Vue vue={v} sources={d.sources} territoire={t.nom} miseAJour={t.cartouche.mise_a_jour} />{/each}
		</div>
	</section>
{/if}

{#if d.cartes.length && t.type === 'commune'}
	<section class="bloc" aria-labelledby="titre-cartes">
		<h2 id="titre-cartes">Sur la carte</h2>
		<ul class="dans-page">
			{#each d.cartes as c (c.slug)}<li><a class="at-puce" href="{lienCarte(c.slug)}?commune={t.code}">{c.titre}</a></li>{/each}
		</ul>
	</section>
{/if}

<nav class="voisins" aria-label="Thème précédent et suivant">
	{#if d.precedent}<a href={lienTheme(t.type, t.slug, d.precedent.slug)}><small>Thème précédent</small>{d.precedent.theme}</a>{:else}<a href={lienTerritoire(t.type, t.slug)}><small>Retour</small>Portrait</a>{/if}
	{#if d.suivant}<a class="suivant" href={lienTheme(t.type, t.slug, d.suivant.slug)}><small>Thème suivant</small>{d.suivant.theme}</a>{/if}
</nav>
