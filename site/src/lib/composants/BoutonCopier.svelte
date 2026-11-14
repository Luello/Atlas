<script>
	// « Copier avec la source » (F-REU-03, RG37) : le texte collé porte toujours sa source et la date des données.
	let { texte, sujet } = $props();
	let etat = $state('');
	let minuterie;
	async function copier() {
		try {
			await navigator.clipboard.writeText(texte);
			etat = 'Copié, avec la source';
		} catch {
			etat = 'Copie refusée par le navigateur';
		}
		clearTimeout(minuterie);
		minuterie = setTimeout(() => (etat = ''), 3000);
	}
</script>

<button type="button" class="copier" onclick={copier} aria-label="Copier {sujet} avec sa source">
	{etat || 'Copier avec la source'}
</button>
<span class="sr-only" role="status">{etat}</span>

<style>
	.copier {
		min-height: 24px;
		padding: 0;
		border: 0;
		background: none;
		color: var(--action);
		font: inherit;
		text-decoration: underline;
		text-underline-offset: 3px;
		cursor: pointer;
	}
	.copier:hover {
		color: var(--action-survol);
	}
</style>
