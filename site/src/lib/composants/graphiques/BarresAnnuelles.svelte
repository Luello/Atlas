<script>
	// Un solde par année : une barre au-dessus de zéro ou au-dessous, pour voir d'un coup d'œil dans quel sens il penche
	// et quand il a changé de sens. Le sens est écrit dans la légende et devant chaque valeur : la couleur (paire
	// divergente d'Atlas) ne le porte jamais seule, et un sens n'est ni bon ni mauvais en soi.
	import { formaterAxe, graduations } from '../../texte.js';
	import Tableau from './Tableau.svelte';

	let { vue, compact = false } = $props();
	let largeur = $state(640);
	let survol = $state(null);
	const H = $derived(compact ? 132 : 240);
	const M = $derived({ h: 16, d: compact ? 4 : 14, b: 22, g: compact ? 40 : 52 });

	const n = $derived(vue.annees.length);
	const connues = $derived(vue.valeurs.filter((v) => v !== null));
	const mini = $derived(Math.min(0, ...connues));
	const maxi = $derived(Math.max(0, ...connues));
	// En petit, l'échelle s'arrête aux valeurs (la place va aux barres) ; seules les graduations qui y tiennent restent.
	// Des nombres entiers n'ont pas de demi-graduation : une commune qui varie d'une unité par an reste lisible.
	const entiers = $derived(connues.every(Number.isInteger));
	const graduationsY = $derived(
		graduations(mini, maxi, compact ? 3 : 4).filter((g) => (!entiers || Number.isInteger(g)) && (!compact || (g >= mini && g <= maxi)))
	);
	const yMin = $derived(compact ? mini - (mini < 0 ? 0.16 * (maxi - mini) : 0) : graduationsY[0]);
	const yMax = $derived(compact ? maxi : graduationsY[graduationsY.length - 1]);
	const pas = $derived((largeur - M.g - M.d) / n);
	const epaisseur = $derived(Math.max(2, Math.min(24, pas - 2)));
	const x = (i) => M.g + pas * i + pas / 2;
	const y = (v) => H - M.b - ((v - yMin) / (yMax - yMin || 1)) * (H - M.h - M.b);
	// Barre arrondie du côté de la valeur, droite contre la ligne du zéro.
	function barre(i, v) {
		const [g, d, z, b] = [x(i) - epaisseur / 2, x(i) + epaisseur / 2, y(0), y(v)];
		const r = Math.min(epaisseur / 2, 4, Math.abs(b - z));
		const s = v > 0 ? 1 : -1;
		return `M${g} ${z}V${b + s * r}Q${g} ${b} ${g + r} ${b}H${d - r}Q${d} ${b} ${d} ${b + s * r}V${z}Z`;
	}
	const etiquettes = $derived.by(() => {
		const saut = Math.max(1, Math.ceil(n / Math.floor((largeur - M.g - M.d) / 46)));
		return vue.annees.map((a, i) => ({ a, i })).filter(({ i }) => (n - 1 - i) % saut === 0);
	});
	const dernier = $derived(vue.valeurs.findLastIndex((v) => v !== null));
	function bouger(ev) {
		const r = ev.currentTarget.getBoundingClientRect();
		survol = Math.max(0, Math.min(n - 1, Math.floor((ev.clientX - r.left - M.g) / pas)));
	}
	const lignes = $derived(vue.annees.map((a, i) => [String(a), ...vue.details.map((d) => d.textes[i]), vue.textes[i]]));
</script>

<ul class="legende-g" aria-hidden="true">
	<li><span class="case case--plus"></span>{vue.plus}</li>
	<li><span class="case case--moins"></span>{vue.moins}</li>
</ul>
<div class="graphique" style:height="{H}px" bind:clientWidth={largeur}>
	<svg width={largeur} height={H} role="img" aria-label="{vue.titre}. {vue.lecture}">
		{#each graduationsY as g (g)}
			<line class="grille" x1={M.g} x2={largeur - M.d} y1={y(g)} y2={y(g)} />
			<text class="axe" x={M.g - 8} y={y(g) + 4} text-anchor="end">{formaterAxe(g)}</text>
		{/each}
		{#each vue.valeurs as v, i (vue.annees[i])}
			{#if v}<path class={v > 0 ? 'plus' : 'moins'} class:estompe={survol !== null && survol !== i} d={barre(i, v)} />{/if}
		{/each}
		<line class="zero" x1={M.g} x2={largeur - M.d} y1={y(0)} y2={y(0)} />
		{#each etiquettes as e (e.a)}
			<text class="axe" x={x(e.i)} y={H - 5} text-anchor="middle">{e.a}</text>
		{/each}
		{#if survol === null && dernier >= 0}
			{@const v = vue.valeurs[dernier]}
			<!-- Au bout de la barre ; au-dessus du zéro seulement si la place manque sous une barre négative. -->
			{@const bas = y(v) + 13 <= H - M.b + 1 ? y(v) + 13 : y(0) - 5}
			<text class="valeur" x={Math.min(x(dernier), largeur - 18)} y={v >= 0 ? y(v) - 5 : bas} text-anchor="middle">{vue.textes[dernier]}</text>
		{/if}
		<!-- svelte-ignore a11y_no_static_element_interactions : le survol complète le tableau, qui reste accessible -->
		<rect x="0" y="0" width={largeur} height={H} fill="transparent" onpointermove={bouger} onpointerleave={() => (survol = null)} />
	</svg>
	{#if survol !== null}
		<div class="infobulle" style:left="{Math.max(0, Math.min(x(survol) + 10, largeur - 190))}px" style:top="4px">
			<b>{vue.annees[survol]}</b>
			{#each vue.details as d (d.nom)}<span>{d.nom} : {d.textes[survol] ?? 'non disponible'}</span>{/each}
			<span class="total">{vue.mesure} : {vue.textes[survol] ?? 'non disponible'}</span>
		</div>
	{/if}
</div>
<Tableau legende={vue.titre} entetes={['Année', ...vue.details.map((d) => d.nom), vue.mesure]} {lignes} />

<style>
	.case--plus {
		background: var(--donnees-div-plus-2);
	}
	.case--moins {
		background: var(--donnees-div-moins-2);
	}
	path.plus {
		fill: var(--donnees-div-plus-2);
	}
	path.moins {
		fill: var(--donnees-div-moins-2);
	}
	path.estompe {
		opacity: 0.45;
	}
	.zero {
		stroke: var(--donnees-reference);
		stroke-width: 1;
	}
	.valeur {
		font: 600 12px var(--font-sans);
		fill: var(--encre);
		font-variant-numeric: tabular-nums;
	}
</style>
