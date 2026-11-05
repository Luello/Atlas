<script>
	import Fiche from '#lib/composants/Fiche.svelte';
	let { data } = $props();
	const f = $derived(data.fiche);
</script>

<svelte:head>
	<title>{f.nom} ({f.code.slice(0, 2)}) · fiche de la commune · Territoires (prototype)</title>
	<meta name="description" content="{f.nom} : {f.cartouche.population_texte} habitants. Chiffres clés, sources, fiabilité et comparaison avec les communes semblables." />
</svelte:head>

<Fiche fiche={f}>
	{#snippet apres()}
		<section class="section" id="comparer" aria-labelledby="titre-comparer">
			<h2 id="titre-comparer">Comment la commune est comparée</h2>
			<div class="texte">
				<p>
					{f.nom} est comparée aux communes de la même région qui ont le même niveau dans la grille communale de
					densité de l'INSEE et une population du même ordre : <b>{f.groupe?.toLowerCase() ?? 'groupe non disponible'}</b>.
					Si ce groupe compte moins de 30 communes, la comparaison se fait avec les communes semblables de toute la France.
				</p>
				<p>
					Le repère montre la moitié centrale du groupe (de la valeur du premier quart à celle du troisième quart) et
					sa médiane. Les mots « plus élevée » et « plus faible » signifient au-dessus ou au-dessous de cette moitié
					centrale. Ils ne disent pas si c'est bien ou mal : cela dépend du contexte local.
				</p>
			</div>
		</section>
	{/snippet}
</Fiche>

<style>
	.texte {
		max-width: var(--largeur-texte);
	}
	.texte p {
		margin: 0 0 12px;
	}
</style>
