<script>
	// Trois niveaux (RG22), distingués par la forme du repère autant que par la couleur (RGAA 3.1, WCAG 1.4.1).
	let { niveau, mot } = $props();
	const CLASSES = { A: 'fiable', B: 'prudence', C: 'indicatif' };
</script>

{#if niveau}
	<span class="at-badge at-badge--{CLASSES[niveau]}">
		<span class="sr-only">Fiabilité : </span>{mot}
	</span>
{/if}
