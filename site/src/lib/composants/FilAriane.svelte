<script>
	import { lienTerritoire } from '../liens.js';
	let { fil } = $props();
</script>

<nav aria-label="Fil d'Ariane géographique">
	<ol class="at-ariane">
		{#each fil as etape, i (etape.niveau)}
			{@const dernier = i === fil.length - 1}
			{@const lien = lienTerritoire(etape.niveau, etape.slug)}
			<li>
				{#if dernier}
					<span aria-current="page">{etape.nom}</span>
				{:else if lien}
					<a href={lien}>{etape.nom}</a>
				{:else}
					<span>{etape.nom}</span>
				{/if}
			</li>
		{/each}
	</ol>
</nav>
