<script>
	// Barres horizontales en HTML : elles se replient sans recalcul et gardent des étiquettes lisibles sur mobile.
	import Tableau from './Tableau.svelte';
	let { vue } = $props();
	const refs = $derived(vue.references ?? []);
	const max = $derived(Math.max(...vue.lignes.flatMap((l) => [l.mesure, ...l.refs.map((r) => r.mesure)]), 1e-9));
	const pct = (v) => `${Math.max(0, (v / max) * 100)}%`;
	const suffixe = $derived(vue.unite === '%' ? ' %' : '');
	const aEffectif = $derived(vue.lignes.some((l) => l.valeur_texte));
	const entetes = $derived([
		'Catégorie',
		vue.unite === '%' ? 'Part' : vue.unite,
		...(aEffectif && vue.unite_valeur ? [vue.unite_valeur[0].toUpperCase() + vue.unite_valeur.slice(1)] : []),
		...refs,
		...(vue.lignes.some((l) => l.fiabilite_mot) ? ['Fiabilité'] : [])
	]);
	const lignes = $derived(
		vue.lignes.map((l) => [
			l.libelle,
			l.mesure_texte + suffixe,
			...(aEffectif && vue.unite_valeur ? [l.valeur_texte] : []),
			...refs.map((n) => {
				const r = l.refs.find((x) => x.nom === n);
				return r ? r.mesure_texte + suffixe : null;
			}),
			...(vue.lignes.some((x) => x.fiabilite_mot) ? [l.fiabilite_mot] : [])
		])
	);
</script>

{#if refs.length}
	<ul class="legende-g" aria-hidden="true">
		<li><span class="case" style:background="var(--donnees-seq-4)"></span>Ce territoire</li>
		{#each refs as r, i (r)}
			<li><span class="repere-ref repere-ref--{i}"></span>{r}</li>
		{/each}
	</ul>
{/if}
<ul class="barres" aria-hidden="true">
	{#each vue.lignes as l (l.libelle)}
		<li>
			<span class="barres__nom">{l.libelle}</span>
			<span class="barres__piste">
				<span class="barres__valeur-g" class:prudent={l.fiabilite === 'C'} class:nulle={l.mesure === 0} style:width={pct(l.mesure)}></span>
				{#each l.refs as r (r.nom)}
					<span class="repere-ref repere-ref--{refs.indexOf(r.nom)}" style:left={pct(r.mesure)} title="{r.nom} : {r.mesure_texte}{suffixe}"></span>
				{/each}
			</span>
			<span class="barres__texte num">{l.mesure_texte}{suffixe}</span>
		</li>
	{/each}
</ul>
{#if vue.unite !== '%' && vue.unite !== '€ par an'}<p class="legende unite">En {vue.unite}.</p>{/if}
<Tableau legende={vue.titre} {entetes} {lignes} />
