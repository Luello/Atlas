<script>
	import Fiche from '#lib/composants/Fiche.svelte';
	import { lienTerritoire } from '#lib/liens.js';
	let { data } = $props();
	const f = $derived(data.fiche);
</script>

<svelte:head>
	<title>{f.nom} · fiche de l'intercommunalité · Territoires (prototype)</title>
	<meta name="description" content="{f.nom} : {f.cartouche.nb_communes} communes, {f.cartouche.population_texte} habitants. Chiffres clés et sources." />
</svelte:head>

<Fiche fiche={f}>
	{#snippet apres()}
		<section class="section" id="communes" aria-labelledby="titre-communes">
			<h2 id="titre-communes">Les {f.communes.length} communes membres</h2>
			<p class="legende">
				Les valeurs de l'intercommunalité sont recalculées à partir de celles de ses communes (sommes, ou rapport des
				sommes pour les taux). Quand des communes manquent, la fiche le dit.
			</p>
			<table class="at-tableau">
				<caption>Communes membres, par ordre alphabétique</caption>
				<thead><tr><th scope="col">Commune</th><th scope="col" class="n">Habitants (2023)</th></tr></thead>
				<tbody>
					{#each f.communes as c (c.code)}
						<tr>
							<th scope="row"><a href={lienTerritoire('commune', c.slug)}>{c.nom}</a></th>
							<td class="n">{c.population_texte}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</section>
	{/snippet}
</Fiche>

<style>
	.at-tableau {
		max-width: 640px;
	}
	.at-tableau tbody th {
		font-weight: 400;
	}
</style>
