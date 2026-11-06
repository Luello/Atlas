<script>
	// Écarts de niveau de vie : du 1er au 9e décile, moitié centrale et médiane, pour chaque territoire.
	import Tableau from './Tableau.svelte';
	let { vue } = $props();
	const toutes = $derived(vue.lignes.flatMap((l) => l.bornes.map((b) => b.valeur)));
	const bas = $derived(Math.min(...toutes) * 0.92);
	const haut = $derived(Math.max(...toutes) * 1.03);
	const pct = (v) => ((v - bas) / (haut - bas)) * 100;
	const b = (l, cle) => l.bornes.find((x) => x.cle === cle);
	const lignes = $derived(vue.lignes[0].bornes.map((x, i) => [x.libelle, ...vue.lignes.map((l) => l.bornes[i].texte + ' €')]));
</script>

<ul class="legende-g" aria-hidden="true">
	<li><span class="case" style:background="var(--donnees-seq-1)"></span>8 habitants sur 10</li>
	<li><span class="case" style:background="var(--donnees-seq-3)"></span>La moitié centrale</li>
	<li><span class="trait trait--v"></span>Médiane</li>
</ul>
<ul class="intervalles" aria-hidden="true">
	{#each vue.lignes as l (l.nom)}
		<li>
			<span class="intervalles__nom">{l.nom}</span>
			<span class="intervalles__piste">
				<span class="i-large" style:left="{pct(b(l, 'D1_SL').valeur)}%" style:width="{pct(b(l, 'D9_SL').valeur) - pct(b(l, 'D1_SL').valeur)}%"></span>
				<span class="i-milieu" style:left="{pct(b(l, 'Q1_SL').valeur)}%" style:width="{pct(b(l, 'Q3_SL').valeur) - pct(b(l, 'Q1_SL').valeur)}%"></span>
				<span class="i-mediane" style:left="{pct(b(l, 'MED_SL').valeur)}%"></span>
			</span>
			<span class="intervalles__bornes num">
				<span>{b(l, 'D1_SL').texte} €</span><b>{b(l, 'MED_SL').texte} €</b><span>{b(l, 'D9_SL').texte} €</span>
			</span>
		</li>
	{/each}
</ul>
<Tableau legende={vue.titre} entetes={['Repère', ...vue.lignes.map((l) => l.nom)]} {lignes} />
