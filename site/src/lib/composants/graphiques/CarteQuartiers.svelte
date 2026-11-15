<script>
	// Carte des quartiers (IRIS) d'une commune : un indicateur au choix, classes établies entre ses quartiers.
	// Un secret ou une valeur non diffusée n'a jamais la couleur d'une valeur (hachures). La liste équivalente au
	// clavier est le tableau « Par quartier », juste au-dessus.
	let { vue } = $props();
	let choix = $state(0);
	let survol = $state(null);
	let bulle = $state({ x: 0, y: 0 });
	let conteneur = $state();
	const couche = $derived(vue.couches[choix]);
	function remplissage(code) {
		const v = couche?.valeurs[code];
		if (v && 'k' in v) return `var(${couche.classes[v.k].teinte})`;
		return 'url(#q-hachure)';
	}
	const texte = (code) => {
		const v = couche?.valeurs[code];
		return !v ? 'non disponible' : (v.t ?? v.m);
	};
	function bouger(ev) {
		const code = ev.target.dataset?.c;
		survol = code ? vue.quartiers.find((q) => q.c === code) : null;
		const r = conteneur.getBoundingClientRect();
		bulle = { x: Math.min(ev.clientX - r.left + 12, r.width - 200), y: Math.max(ev.clientY - r.top - 12, 4) };
	}
</script>

<label class="filtre">
	<span>Indicateur</span>
	<select bind:value={choix}>
		{#each vue.couches as c, i (c.id)}<option value={i}>{c.titre}</option>{/each}
	</select>
</label>
<div class="carte-quartiers">
	<div class="carte-quartiers__vue" bind:this={conteneur} style:aspect-ratio="{vue.largeur} / {vue.hauteur}">
		<!-- svelte-ignore a11y_no_static_element_interactions : le tableau « Par quartier » est l'équivalent au clavier -->
		<svg viewBox={vue.viewBox} role="img" aria-label="Carte des quartiers : {couche?.titre}. Valeurs dans le tableau Par quartier." onpointermove={bouger} onpointerleave={() => (survol = null)}>
			<defs>
				<pattern id="q-hachure" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
					<rect width="12" height="12" fill="var(--surface-sourde)" /><line x1="0" y1="0" x2="0" y2="12" stroke="var(--donnees-secret)" stroke-width="3" />
				</pattern>
			</defs>
			<g class="communes">{#each vue.quartiers as q (q.c)}<path d={q.d} data-c={q.c} fill={remplissage(q.c)} />{/each}</g>
			<path class="limite-dep" d={vue.contour} vector-effect="non-scaling-stroke" />
			{#if survol}<path class="commune-survol" d={survol.d} vector-effect="non-scaling-stroke" />{/if}
		</svg>
		{#if survol}
			<div class="infobulle" style:left="{bulle.x}px" style:top="{bulle.y}px"><b>{survol.n}</b><span>{texte(survol.c)}</span></div>
		{/if}
	</div>
	<div class="at-legende">
		<p class="at-legende__titre">{couche?.titre} <small>({couche?.unite})</small></p>
		{#each couche?.classes ?? [] as c (c.libelle)}
			<div class="at-legende__ligne"><span class="at-legende__case" style:background="var({c.teinte})"></span><span class="num">{c.libelle}</span></div>
		{/each}
		<div class="at-legende__ligne"><span class="at-legende__case case-secret"></span><span>Non diffusé ou secret</span></div>
	</div>
</div>
