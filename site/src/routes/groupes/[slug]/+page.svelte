<script>
	import { lienTerritoire } from '#lib/liens.js';
	let { data } = $props();
	const g = $derived(data.groupe);
</script>

<svelte:head>
	<title>{g.libelle} · groupe de comparaison · Territoires (prototype)</title>
</svelte:head>

<section class="section">
	<h1 class="serif">Groupe de comparaison</h1>
	<p class="chapo"><b>{g.libelle}</b> : {g.taille} communes.</p>
	<p class="legende">
		Les communes sont comparées à celles de leur région qui ont le même niveau de la grille de densité et la même
		tranche de population ; si ce groupe compte moins de 30 communes, il est élargi à la France. La liste est
		alphabétique : elle dit qui compose le groupe, sans aucune valeur ni classement.
	</p>
	<ul class="membres">
		{#each g.membres as m (m.code)}
			<li>
				{#if m.slug}<a href={lienTerritoire('commune', m.slug)}>{m.nom}</a>{:else}{m.nom}{/if}
				<span class="legende num">({m.departement})</span>
			</li>
		{/each}
	</ul>
</section>

<style>
	h1 {
		font-size: 36px;
		line-height: 42px;
		margin: 0 0 12px;
	}
	.chapo {
		font-size: 18px;
		margin: 0 0 8px;
	}
	.membres {
		columns: 3 240px;
		column-gap: 24px;
		padding: 0;
		margin: 20px 0 0;
		list-style: none;
	}
	.membres li {
		break-inside: avoid;
		padding: 3px 0;
	}
</style>
