<script>
	// Le même contenu que le graphique, en tableau : lisible sans couleur et au lecteur d'écran. Une cellule peut être
	// un texte, ou { texte, sens, depuis } pour porter sa tendance depuis la ligne précédente.
	import Tendance from './Tendance.svelte';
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
							{#if j === 0}<th scope="row">{c}</th>{:else if c && typeof c === 'object'}<td class="n num" style:white-space={c.sens ? 'nowrap' : null}>{c.texte ?? '—'}{#if c.sens}<Tendance sens={c.sens} depuis={c.depuis} />{/if}</td>{:else}<td class="n num">{c ?? '—'}</td>{/if}
						{/each}
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</details>
