<script>
	import { resolve } from '$app/paths';
	import Recherche from '#lib/composants/Recherche.svelte';
	import Vue from '#lib/composants/Vue.svelte';
	import { lienApercu, lienCarte, lienCentreTheme, lienIndicateur } from '#lib/liens.js';

	let { data } = $props();
	const t = $derived(data.theme);
	const disponible = $derived(t.disponible);
</script>

<svelte:head>
	<title>{t.theme} · {data.departement.nom} · Territoires (prototype)</title>
	<meta name="description" content="{t.theme} : {t.question}" />
</svelte:head>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/indicateurs') + '/'}>Indicateurs</a></li>
		<li><span aria-current="page">{t.theme}</span></li>
	</ol>
</nav>

<header class="page-tete page-tete--seule">
	<div>
		<p class="surtitre">{disponible ? data.departement.nom : 'Thème à venir'}</p>
		<h1 class="serif">{t.theme}</h1>
		<p class="chapo">{t.question}</p>
	</div>
</header>

{#if disponible}
	<section class="bloc choix-territoire" aria-labelledby="titre-choix">
		<h2 id="titre-choix" class="sr-only">Voir ce thème pour un territoire</h2>
		<Recherche ident="recherche-theme" theme={t.slug} etiquette="Voir ce thème pour une commune ou une intercommunalité" />
	</section>
	{#if data.vues.length}
		<section class="bloc" aria-labelledby="titre-dep">
			<h2 id="titre-dep">En {data.departement.nom}</h2>
			<div class="vues">
				{#each data.vues as v (v.id)}<Vue vue={v} sources={data.sources} territoire={data.departement.nom} miseAJour={data.miseAJour} />{/each}
			</div>
		</section>
	{/if}
{:else}
	<p class="at-bandeau bandeau-seul">
		Ce thème est défini, mais ses sources ne sont pas encore intégrées. Aucun chiffre n'est affiché ici : rien n'est
		estimé en attendant.
	</p>
{/if}

{#if data.cartes.length}
	<section class="bloc" aria-labelledby="titre-cartes">
		<h2 id="titre-cartes">Sur la carte</h2>
		<ul class="atlas">
			{#each data.cartes as c (c.slug)}
				<li>
					<a href={lienCarte(c.slug)}>
						<img src={lienApercu(c.slug)} alt="" loading="lazy" width={data.dimensions.largeur} height={data.dimensions.hauteur} />
						<span class="atlas__titre">{c.titre}</span>
						<span class="legende">{c.unite}</span>
						<span class="source-ligne">Source : {c.source}</span>
					</a>
				</li>
			{/each}
		</ul>
		<p class="legende attribution">Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL.</p>
	</section>
{/if}

<section class="bloc catalogue" aria-labelledby="titre-ind">
	<h2 id="titre-ind">{disponible ? 'Les indicateurs du thème' : 'Les indicateurs attendus'}</h2>
	<ul>
		{#each data.indicateurs as e (e.id)}
			<li>
				<a href={lienIndicateur(e.slug)}>{e.libelle}</a>
				{#if e.definition}<span class="legende">{e.definition}</span>{/if}
				{#if e.calcule}<span class="at-etat at-etat--oui">Disponible</span>
				{:else if e.visible_dans}<span class="at-etat at-etat--oui">Dans la page thème</span>
				{:else}<span class="at-etat at-etat--non">À venir</span>{/if}
			</li>
		{/each}
	</ul>
</section>

{#if data.precedent || data.suivant}
	<nav class="voisins" aria-label="Thème précédent et suivant">
		{#if data.precedent}<a href={lienCentreTheme(data.precedent.slug)}><small>Thème précédent</small>{data.precedent.theme}</a>{:else}<span></span>{/if}
		{#if data.suivant}<a class="suivant" href={lienCentreTheme(data.suivant.slug)}><small>Thème suivant</small>{data.suivant.theme}</a>{/if}
	</nav>
{/if}
