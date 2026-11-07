<script>
	// « ? » discret : ce qui est réellement calculé, les choix faits (dont ceux qui attendent une décision), les règles
	// appliquées et les anomalies repérées. Bouton d'ouverture standard : clavier, Échap, état annoncé.
	import { resolve } from '$app/paths';

	let { id, titre, calcul = [], choix = [], regles = [], anomalies = [], lignes = [] } = $props();
	let ouvert = $state(false);
	let bouton = $state();
	let ancre = $state();
	function dehors(ev) {
		if (ouvert && ancre && !ancre.contains(ev.target)) ouvert = false;
	}
	const attention = $derived(anomalies.some((a) => a.niveau === 'attention'));
	const aDecider = $derived(choix.some((c) => c.statut === 'provisoire'));
	function clavier(ev) {
		if (ev.key === 'Escape' && ouvert) {
			ouvert = false;
			bouton?.focus();
		}
	}
</script>

<svelte:window onclick={dehors} onkeydown={clavier} />
<span class="methode-ancre" bind:this={ancre}>
<button
	bind:this={bouton}
	type="button"
	class="methode__bouton"
	class:methode__bouton--alerte={anomalies.length}
	aria-expanded={ouvert}
	aria-controls="methode-{id}"
	aria-label="Comment c'est calculé : {titre}{anomalies.length ? `, ${anomalies.length} anomalie${anomalies.length > 1 ? 's' : ''} repérée${anomalies.length > 1 ? 's' : ''}` : ''}"
	title="Comment c'est calculé"
	onclick={() => (ouvert = !ouvert)}
>?</button>
{#if ouvert}
	<div class="methode" id="methode-{id}" role="region" aria-label="Méthode : {titre}">
		{#if anomalies.length}
			<p class="methode__titre">Anomalie{anomalies.length > 1 ? 's' : ''} repérée{anomalies.length > 1 ? 's' : ''}</p>
			<ul>
				{#each anomalies as a, i (i)}<li class:fort={a.niveau === 'attention'}>{a.texte}</li>{/each}
			</ul>
		{/if}
		{#if calcul.length || lignes.length}
			<p class="methode__titre">Calcul</p>
			<ul>{#each [...calcul, ...lignes] as l, i (i)}<li>{l}</li>{/each}</ul>
		{/if}
		{#if choix.length}
			<p class="methode__titre">Choix faits</p>
			<ul>
				{#each choix as c, i (i)}
					<li>{#if c.statut === 'provisoire'}<span class="a-decider">À décider</span>{/if}{c.texte}</li>
				{/each}
			</ul>
		{/if}
		{#if regles.length}
			<p class="methode__titre">Règles appliquées</p>
			<ul>{#each regles as r, i (i)}<li>{r}</li>{/each}</ul>
		{/if}
		<p class="methode__pied">
			{#if aDecider || attention}<a href={resolve('/sources-et-methode/controles') + '/'}>Contrôles et décisions en attente</a>{:else}<a href={resolve('/sources-et-methode') + '/'}>Sources et méthode</a>{/if}
		</p>
	</div>
{/if}
</span>
