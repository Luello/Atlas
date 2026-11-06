<script>
	// Le même contenu que le graphique, en tableau : lisible sans couleur et au lecteur d'écran.
	let { legende, entetes, lignes } = $props();
</script>

<details class="vue__tableau">
	<summary>Voir les données en tableau</summary>
	<div class="defile">
		<table class="at-tableau">
			<caption class="sr-only">{legende}</caption>
			<thead>
				<tr>{#each entetes as e, i (i)}<th scope="col" class:n={i > 0}>{e}</th>{/each}</tr>
			</thead>
			<tbody>
				{#each lignes as l, i (i)}
					<tr>
						{#each l as c, j (j)}
							{#if j === 0}<th scope="row">{c}</th>{:else}<td class="n num">{c ?? '—'}</td>{/if}
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</details>
