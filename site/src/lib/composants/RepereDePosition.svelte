<script>
	// Repère de position (F-CMP) : moitié centrale du groupe (premier à troisième quartile), médiane, valeur.
	// Le dessin est décoratif ; la même information est donnée en texte juste en dessous (RGAA 1.2).
	let { valeur, comparaison } = $props();

	const PHRASES = {
		proche: 'Dans la moitié centrale des communes semblables',
		'plus élevée': 'Plus élevée que les trois quarts des communes semblables',
		'plus faible': 'Plus faible que les trois quarts des communes semblables'
	};

	const c = $derived(comparaison);
	const etendue = $derived(
		Math.max(Math.abs(valeur - c.mediane), c.q3 - c.q1, Math.abs(c.mediane) * 0.05, 1e-9) * 1.3
	);
	const min = $derived(c.mediane - etendue);
	const pct = (v) => Math.min(100, Math.max(0, ((v - min) / (2 * etendue)) * 100));
</script>

<div class="repere">
	<p class="repere__position"><span class="at-pos">{PHRASES[c.position] ?? c.position}</span></p>
	<div class="at-repere" aria-hidden="true">
		<div class="at-repere__axe"></div>
		<div class="at-repere__milieu" style:left="{pct(c.q1)}%" style:width="{pct(c.q3) - pct(c.q1)}%"></div>
		<div class="at-repere__mediane" style:left="{pct(c.mediane)}%"></div>
		<div class="at-repere__point" style:left="{pct(valeur)}%"></div>
	</div>
	<p class="legende">
		{c.texte_equivalent}. Groupe : {c.groupe} ({c.taille} communes{c.portee === 'France' ? ', France entière' : ''}).
	</p>
</div>

<style>
	.repere {
		display: flex;
		flex-direction: column;
		gap: 6px;
	}
	.repere p {
		margin: 0;
	}
</style>
