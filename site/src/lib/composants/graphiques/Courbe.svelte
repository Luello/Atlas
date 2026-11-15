<script>
	import { formaterAxe, graduations } from '../../texte.js';
	import { COULEURS } from './palette.js';
	import Tableau from './Tableau.svelte';
	import Tendance from './Tendance.svelte';

	let { vue } = $props();
	let largeur = $state(640);
	let survol = $state(null);
	const H = 240;
	const M = { h: 14, d: 14, b: 26, g: 52 };

	const annees = $derived(vue.annees);
	const series = $derived(vue.series);
	const valeurs = $derived(series.flatMap((s) => s.points.map((p) => p[1])).filter((v) => v !== null));
	const graduationsY = $derived(graduations(Math.min(0, ...valeurs), Math.max(...valeurs)));
	const yMin = $derived(graduationsY[0]);
	const yMax = $derived(graduationsY[graduationsY.length - 1]);
	const x = (a) => M.g + ((a - annees[0]) / (annees[annees.length - 1] - annees[0] || 1)) * (largeur - M.g - M.d);
	const y = (v) => H - M.b - ((v - yMin) / (yMax - yMin || 1)) * (H - M.h - M.b);
	// Une valeur absente coupe la courbe : un secret n'est jamais interpolé.
	function trace(points) {
		let d = '';
		let leve = true;
		for (const [a, v] of points) {
			if (v === null) {
				leve = true;
				continue;
			}
			d += `${leve ? 'M' : 'L'}${x(a).toFixed(1)} ${y(v).toFixed(1)}`;
			leve = false;
		}
		return d;
	}
	const etiquettes = $derived.by(() => {
		const utile = largeur - M.g - M.d;
		const pas = Math.max(1, Math.ceil(annees.length / Math.floor(utile / 52)));
		const dernier = annees.length - 1;
		return annees.filter((_, i) => (dernier - i) % pas === 0);
	});
	function bouger(ev) {
		const r = ev.currentTarget.getBoundingClientRect();
		const px = ev.clientX - r.left;
		survol = annees.reduce((m, a) => (Math.abs(x(a) - px) < Math.abs(x(m) - px) ? a : m), annees[0]);
	}
	// Tendance de chaque valeur depuis la précédente connue de sa série (années de recensement espacées comprises).
	function tendance(s, a) {
		const i = s.points.findIndex((p) => p[0] === a);
		const p = s.points[i];
		if (!p || p[1] === null) return null;
		const avant = s.points.slice(0, i).findLast((q) => q[1] !== null);
		if (!avant) return null;
		return { sens: p[1] > avant[1] ? 'hausse' : p[1] < avant[1] ? 'baisse' : 'stable', depuis: String(avant[0]) };
	}
	const lignes = $derived(
		annees.map((a) => [String(a), ...series.map((s) => ({ texte: s.points.find((p) => p[0] === a)?.[2] ?? null, ...tendance(s, a) }))])
	);
</script>

{#if series.length > 1}
	<ul class="legende-g" aria-hidden="true">
		{#each series as s, i (s.nom)}
			<li><span class="trait" style:background={COULEURS[i]}></span>{s.nom}</li>
		{/each}
	</ul>
{/if}
<div class="graphique" bind:clientWidth={largeur}>
	<svg width={largeur} height={H} role="img" aria-label="{vue.titre}. {vue.lecture}">
		{#each graduationsY as g (g)}
			<line class="grille" x1={M.g} x2={largeur - M.d} y1={y(g)} y2={y(g)} />
			<text class="axe" x={M.g - 8} y={y(g) + 4} text-anchor="end">{formaterAxe(g)}</text>
		{/each}
		{#each etiquettes as a (a)}
			<text class="axe" x={x(a)} y={H - 7} text-anchor="middle">{a}</text>
		{/each}
		{#if survol !== null}<line class="repere" x1={x(survol)} x2={x(survol)} y1={M.h} y2={H - M.b} />{/if}
		{#each series as s, i (s.nom)}
			<path d={trace(s.points)} fill="none" stroke={COULEURS[i]} stroke-width="2" stroke-linejoin="round" stroke-linecap="round" />
			{#if annees.length <= 12 || survol !== null}
				{#each s.points as p (p[0])}
					{#if p[1] !== null && (annees.length <= 12 || p[0] === survol)}
						<circle cx={x(p[0])} cy={y(p[1])} r="4" fill={COULEURS[i]} stroke="var(--surface)" stroke-width="2" />
					{/if}
				{/each}
			{/if}
		{/each}
		<!-- svelte-ignore a11y_no_static_element_interactions : le survol complète le tableau, qui reste accessible -->
		<rect x="0" y="0" width={largeur} height={H} fill="transparent" onpointermove={bouger} onpointerleave={() => (survol = null)} />
	</svg>
	{#if survol !== null}
		<div class="infobulle" style:left="{Math.min(x(survol) + 10, largeur - 190)}px" style:top="8px">
			<b>{survol}</b>
			{#each series as s (s.nom)}
				<span>{series.length > 1 ? `${s.nom} : ` : ''}{s.points.find((p) => p[0] === survol)?.[2] ?? 'non disponible'}{#if tendance(s, survol)}<Tendance {...tendance(s, survol)} />{/if}</span>
			{/each}
		</div>
	{/if}
</div>
<Tableau legende={vue.titre} entetes={['Année', ...series.map((s) => s.nom)]} {lignes} />
