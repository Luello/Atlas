<script>
	import { formaterAxe, formaterNombre, graduations } from '../../texte.js';
	import { COULEURS, plier } from './palette.js';
	import Tableau from './Tableau.svelte';

	// `compact` : dans « L'essentiel ». Une catégorie peut porter le rang de sa couleur (`teinte`) : elle la garde sur toutes
	// les fiches, même quand une autre, toute à zéro, n'y figure pas.
	let { vue, compact = false } = $props();
	let largeur = $state(640);
	let survol = $state(null);
	const H = $derived(compact ? 132 : 240);
	const M = $derived(compact ? { h: 10, d: 4, b: 22, g: 40 } : { h: 12, d: 8, b: 26, g: 52 });
	const teinte = (c, i) => COULEURS[c.teinte ?? i] ?? COULEURS[i];

	const cats = $derived(plier(vue.categories));
	const n = $derived(vue.periodes.length);
	const totaux = $derived(vue.periodes.map((_, i) => cats.reduce((s, c) => s + c.valeurs[i], 0)));
	const graduationsY = $derived(graduations(0, Math.max(...totaux), compact ? 3 : 4));
	const yMax = $derived(graduationsY[graduationsY.length - 1]);
	const y = (v) => H - M.b - (v / (yMax || 1)) * (H - M.h - M.b);
	const pasX = $derived((largeur - M.g - M.d) / n);
	const barre = $derived(Math.min(44, pasX * 0.62));
	const xB = (i) => M.g + pasX * i + (pasX - barre) / 2;
	const empile = (i) => {
		let base = 0;
		return cats.map((c, j) => {
			const h = y(0) - y(c.valeurs[i]);
			const s = { j, y: y(base + c.valeurs[i]), h };
			base += c.valeurs[i];
			return s;
		});
	};
	const pasEtiquette = $derived(Math.max(1, Math.ceil(n / Math.floor((largeur - M.g) / 46))));
	const decimales = $derived(vue.unite === 'hectares' ? 2 : 0);
	const lignes = $derived(
		vue.periodes.map((p, i) => [p, ...vue.categories.map((c) => c.textes[i]), vue.totaux[i]])
	);
</script>

<ul class="legende-g" aria-hidden="true">
	{#each cats as c, i (c.libelle)}
		<li><span class="case" style:background={teinte(c, i)}></span>{c.libelle}</li>
	{/each}
</ul>
<div class="graphique" bind:clientWidth={largeur}>
	<svg width={largeur} height={H} role="img" aria-label="{vue.titre}. {vue.lecture}">
		{#each graduationsY as g (g)}
			<line class="grille" x1={M.g} x2={largeur - M.d} y1={y(g)} y2={y(g)} />
			<text class="axe" x={M.g - 8} y={y(g) + 4} text-anchor="end">{formaterAxe(g)}</text>
		{/each}
		{#each vue.periodes as p, i (p)}
			{#each empile(i) as s (s.j)}
				{#if s.h > 0.4}
					<rect x={xB(i)} y={s.y} width={barre} height={Math.max(0.5, s.h - (s.h > 3 ? 2 : 0))} rx="2" fill={teinte(cats[s.j], s.j)} opacity={survol === null || survol === i ? 1 : 0.45} />
				{/if}
			{/each}
			{#if (n - 1 - i) % pasEtiquette === 0}
				<text class="axe" x={xB(i) + barre / 2} y={H - 7} text-anchor="middle">{p}</text>
			{/if}
			<!-- svelte-ignore a11y_no_static_element_interactions : le survol complète le tableau, qui reste accessible -->
			<rect x={M.g + pasX * i} y="0" width={pasX} height={H} fill="transparent" onpointerenter={() => (survol = i)} onpointerleave={() => (survol = null)} />
		{/each}
	</svg>
	{#if survol !== null}
		<div class="infobulle" style:left="{Math.min(xB(survol) + barre + 8, largeur - 200)}px" style:top="8px">
			<b>{vue.periodes[survol]}</b>
			{#each cats as c (c.libelle)}
				{#if c.valeurs[survol]}<span>{c.libelle} : {formaterNombre(c.valeurs[survol], decimales)}</span>{/if}
			{/each}
			<span class="total">Total : {vue.totaux[survol]} {vue.unite}</span>
		</div>
	{/if}
</div>
<Tableau legende={vue.titre} entetes={['Période', ...vue.categories.map((c) => c.libelle), 'Total']} {lignes} />
