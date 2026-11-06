<script>
	// Points signalés (V-POS) : repérés automatiquement, au plus trois par famille ; jamais un classement (RG20).
	// `lien` donne l'adresse d'un indicateur : sa page thème depuis le portrait, son ancre dans une page thème.
	let { points, groupe, lien = (id) => `#${id}` } = $props();
	const vide = $derived(!points.attention.length && !points.forts.length);
</script>

{#if vide}
	<p class="at-bandeau">
		Aucun point ne ressort de la comparaison avec les communes semblables{groupe ? ` (${groupe.toLowerCase()})` : ''},
		ou les données qui permettraient de les repérer ne sont pas encore disponibles.
	</p>
{:else}
	<div class="signaux">
		{#if points.attention.length}
			<section class="at-signal at-signal--attention" aria-labelledby="titre-attention">
				<h3 id="titre-attention">Points d'attention</h3>
				<ul>
					{#each points.attention as p (p.indicateur)}<li><a href={lien(p.indicateur)}>{p.texte}</a></li>{/each}
				</ul>
			</section>
		{/if}
		{#if points.forts.length}
			<section class="at-signal at-signal--fort" aria-labelledby="titre-forts">
				<h3 id="titre-forts">Points forts</h3>
				<ul>
					{#each points.forts as p (p.indicateur)}<li><a href={lien(p.indicateur)}>{p.texte}</a></li>{/each}
				</ul>
			</section>
		{/if}
	</div>
	<p class="legende">
		Repérés automatiquement : valeurs parmi les 10 % les plus élevées ou les plus faibles des communes
		semblables. Ils invitent à regarder de plus près ; ils ne jugent pas la commune.
	</p>
{/if}

<style>
	.signaux {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(min(100%, 280px), 1fr));
		gap: 16px;
	}
	p.legende {
		margin: 8px 0 0;
	}
</style>
