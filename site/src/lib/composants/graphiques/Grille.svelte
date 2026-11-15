<script>
	// Tableau à double entrée : chaque cellule dit sa valeur ou pourquoi elle manque (non diffusé, non calculable),
	// et, dans une suite d'années, sa tendance depuis l'année précédente.
	import Tendance from './Tendance.svelte';
	let { vue } = $props();
</script>

<div class="defile grille-vue">
	<table class="at-tableau">
		<caption class="sr-only">{vue.titre}</caption>
		<thead>
			<tr>{#each vue.entetes as e, i (i)}<th scope="col" class:n={i > 0}>{e}</th>{/each}</tr>
		</thead>
		<tbody>
			{#each vue.lignes as l, i (i)}
				<tr>
					<th scope="row">{l.libelle}{#if l.precision}<small class="grille-vue__precision">{l.precision}</small>{/if}</th>
					{#each l.cellules as c, j (j)}
						<td class="n num" class:grille-vue__manque={c.etat !== 'valeur'} style:white-space={c.evolution ? 'nowrap' : null}>{c.texte}{#if c.evolution}<Tendance {...c.evolution} />{/if}</td>
					{/each}
				</tr>
			{/each}
		</tbody>
	</table>
</div>
