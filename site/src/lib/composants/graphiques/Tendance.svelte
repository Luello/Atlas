<script>
	// Repère de tendance : une flèche et, si on la connaît, l'écart signé depuis la valeur précédente. Volontairement
	// neutre : une hausse n'est ni bonne ni mauvaise en soi (plus de plaintes enregistrées peut être un progrès).
	// La forme porte le sens, jamais la couleur seule ; le lecteur d'écran entend la phrase complète.
	let { sens, ecart = null, depuis = null } = $props();
	const fleche = $derived({ hausse: '▲', baisse: '▼', stable: '=' }[sens]);
	const phrase = $derived(
		`${sens === 'stable' ? 'stable' : `en ${sens}${ecart ? ` (${ecart})` : ''}`}${depuis ? ` par rapport à ${depuis}` : ''}`
	);
</script>

<span class="tendance tendance--{sens}" title={phrase}><span aria-hidden="true">{fleche}{ecart && sens !== 'stable' ? ` ${ecart}` : ''}</span><span class="sr-only">, {phrase}</span></span>

<style>
	.tendance {
		display: inline-block;
		margin-left: 0.4em;
		color: var(--encre-2);
		font-size: 0.8em;
		white-space: nowrap;
	}
	.tendance--hausse span:first-child,
	.tendance--baisse span:first-child {
		font-weight: 600;
	}
</style>
