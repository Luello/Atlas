<script>
	let { vue } = $props();
	const PAS = 8;
	let dispositif = $state('');
	let tout = $state(false);
	const dispositifs = $derived([...new Set(vue.lignes.map((l) => l.dispositif))].sort());
	const lignes = $derived(vue.lignes.filter((l) => !dispositif || l.dispositif === dispositif));
	const montrees = $derived(tout ? lignes : lignes.slice(0, PAS));
</script>

{#if dispositifs.length > 1}
	<label class="filtre">
		<span>Dispositif</span>
		<select bind:value={dispositif}>
			<option value="">Tous ({vue.lignes.length})</option>
			{#each dispositifs as d (d)}<option value={d}>{d}</option>{/each}
		</select>
	</label>
{/if}
<div class="defile">
	<table class="at-tableau">
		<caption class="sr-only">{vue.titre}, du plus récent au plus ancien</caption>
		<thead>
			<tr><th scope="col">Année</th><th scope="col">Projet</th><th scope="col">Dispositif</th><th scope="col" class="n">Subvention</th><th scope="col" class="n">Coût HT</th></tr>
		</thead>
		<tbody>
			{#each montrees as l, i (i)}
				<tr>
					<td class="num">{l.annee}</td>
					<td>{l.intitule}</td>
					<td>{l.dispositif}</td>
					<td class="n num">{l.subvention_texte} €</td>
					<td class="n num">{l.cout_texte ? `${l.cout_texte} €` : '—'}</td>
				</tr>
			{/each}
		</tbody>
	</table>
</div>
{#if lignes.length > PAS}
	<button class="at-btn at-btn--discret" type="button" onclick={() => (tout = !tout)}>
		{tout ? 'Réduire la liste' : `Afficher les ${lignes.length} projets`}
	</button>
{/if}
