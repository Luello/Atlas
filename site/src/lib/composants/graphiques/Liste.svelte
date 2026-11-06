<script>
	// Inventaire par sous-domaine, par ordre de la nomenclature : il dit ce qui existe, sans comparer.
	import { normaliser } from '../../texte.js';
	let { vue } = $props();
	let filtre = $state('');
	const q = $derived(normaliser(filtre));
	const groupes = $derived(
		vue.groupes
			.map((g) => ({ ...g, types: q ? g.types.filter((t) => normaliser(t.libelle).includes(q)) : g.types }))
			.filter((g) => g.types.length)
	);
</script>

{#if vue.groupes.length}
	<label class="filtre">
		<span class="sr-only">Filtrer cette liste</span>
		<input type="search" placeholder="Filtrer : pharmacie, école, boulangerie…" bind:value={filtre} />
	</label>
	<div class="inventaire">
		{#each groupes as g (g.code)}
			<details open={!!q}>
				<summary><span>{g.libelle}</span><span class="num compte">{g.total_texte}</span></summary>
				<ul>
					{#each g.types as t (t.code)}<li><span>{t.libelle}</span><span class="num">{t.valeur_texte}</span></li>{/each}
				</ul>
			</details>
		{:else}
			<p class="legende">Aucun équipement ne correspond à ce filtre.</p>
		{/each}
	</div>
{:else}
	<p class="legende">Aucun équipement de ce domaine n'est recensé ici.</p>
{/if}
