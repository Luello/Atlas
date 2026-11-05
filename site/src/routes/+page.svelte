<script>
	import { resolve } from '$app/paths';
	import Recherche from '#lib/composants/Recherche.svelte';
	import { lienTerritoire } from '#lib/liens.js';
	import { formaterNombre } from '#lib/texte.js';

	let { data } = $props();
	const nbCommunes = $derived(data.index.filter((e) => e.t === 'commune').length);
</script>

<svelte:head>
	<title>Comprendre un territoire de {data.meta.departement.nom} · Territoires (prototype)</title>
	<meta name="description" content="Fiches des communes et intercommunalités de {data.meta.departement.nom} : données publiques, sources et fiabilité." />
</svelte:head>

<section class="section">
	<h1 class="serif titre">Comprendre un territoire de {data.meta.departement.nom}</h1>
	<p class="chapo">
		Une fiche par commune et par intercommunalité : les chiffres clés, leur source, leur fiabilité, et une
		comparaison avec des communes semblables. {formaterNombre(nbCommunes)} communes, géographie au 1er janvier 2026.
	</p>
	<Recherche index={data.index} />
	<noscript><p>Sans JavaScript, utilisez la <a href={resolve('/communes')}>liste de toutes les communes</a>.</p></noscript>
</section>

<section class="section" aria-labelledby="titre-epci">
	<h2 id="titre-epci">Les {data.epci.length} intercommunalités</h2>
	<ul class="liste-epci">
		{#each data.epci as e (e.c)}
			<li>
				<a href={lienTerritoire('epci', e.s)}>{e.n}</a>
				<span class="legende num">{formaterNombre(e.p)} habitants</span>
			</li>
		{/each}
	</ul>
	<p><a href={resolve('/communes')}>Toutes les communes, de A à Z</a></p>
</section>

<style>
	.titre {
		font-size: 40px;
		line-height: 46px;
		margin: 0 0 12px;
	}
	.chapo {
		max-width: var(--largeur-texte);
		font-size: 18px;
		line-height: 28px;
		color: var(--encre-2);
		margin: 0 0 24px;
	}
	.liste-epci {
		columns: 2 320px;
		column-gap: 32px;
		padding: 0;
		list-style: none;
		margin: 0 0 16px;
	}
	.liste-epci li {
		break-inside: avoid;
		display: flex;
		flex-direction: column;
		padding: 8px 0;
		border-bottom: 1px solid var(--filet);
	}
</style>
