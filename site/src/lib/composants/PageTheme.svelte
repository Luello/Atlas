<script>
	import { lienCarte, lienTerritoire, lienTheme } from '../liens.js';
	import CarteIndicateur from './CarteIndicateur.svelte';
	import PointsSignales from './PointsSignales.svelte';
	import Vue from './Vue.svelte';

	let { t, d } = $props();
	const aPoints = $derived(d.points && (d.points.attention.length || d.points.forts.length));
	const avecValeur = $derived(d.vues.filter((v) => v.type !== 'etat'));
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
	{#if d.precedent}<a href={lienTheme(t.type, t.slug, d.precedent.slug)}><small>Thème précédent</small>{d.precedent.theme}</a>{:else}<a href={lienTerritoire(t.type, t.slug)}><small>Retour</small>Carte et portrait</a>{/if}
	{#if d.suivant}<a class="suivant" href={lienTheme(t.type, t.slug, d.suivant.slug)}><small>Thème suivant</small>{d.suivant.theme}</a>{/if}
</nav>
