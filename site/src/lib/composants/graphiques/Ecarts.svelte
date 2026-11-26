<script>
	// Écarts par catégorie : barres divergentes de part et d'autre d'un axe zéro, pour voir d'un coup d'œil ce qui a
	// gagné ou perdu depuis une année de repère, au choix du lecteur. Les catégories restent dans l'ordre de la
	// nomenclature, jamais triées par valeur. Le signe est écrit à côté de chaque barre : la couleur (paire divergente
	// d'Atlas) ne porte jamais seule le sens, et une hausse n'est ni bonne ni mauvaise en soi.
	import Tableau from './Tableau.svelte';
	import { formaterNombre } from '../../texte.js';

	let { vue, compact = false } = $props();
	const n = $derived(vue.annees.length);
	const derniere = $derived(vue.annees[n - 1]);
	let choix = $state(0);
	const base = $derived(Math.min(choix, n - 2));
	const signe = (x) => (x > 0 ? `+${formaterNombre(x)}` : x < 0 ? `−${formaterNombre(-x)}` : '0');
	const lignes = $derived(vue.lignes.map((l) => ({ ...l, e: l.valeurs[n - 1] - l.valeurs[base] })));
	const max = $derived(Math.max(1, ...lignes.map((l) => Math.abs(l.e))));
	const largeur = (e) => `${(Math.abs(e) / max) * 50}%`;
	const ecartTotal = $derived(vue.total ? vue.total.valeurs[n - 1] - vue.total.valeurs[base] : null);
	const unite = $derived(vue.unite ?? '');
	// Le moment de chaque année, tel que la source le mesure : « fin 2025 » (au 31 décembre) par défaut, ou ce que la
	// vue indique (« au 4e trimestre 2025 », « depuis 2015 »).
	const M = $derived({ quand: 'fin', depuis: 'fin', entete: 'Fin', ...(vue.moment ?? {}) });
	const quand = (a) => `${M.quand} ${a}`;
	const depuis = (a) => `depuis ${M.depuis ? `${M.depuis} ` : ''}${a}`;
	const entetes = $derived(['Catégorie', ...vue.annees.map((a) => `${M.entete} ${a}`), `Écart ${depuis(vue.annees[base])}`]);
	const tableau = $derived([
		...lignes.map((l) => [l.libelle, ...l.textes, signe(l.e)]),
		...(vue.total ? [['Ensemble', ...vue.total.textes, signe(ecartTotal)]] : [])
	]);
</script>

<div class="ecarts" class:compact>
	{#if n > 2}
		<div class="ecarts__repere" role="group" aria-label="Année de repère de l'écart">
			<span>Écart depuis{M.depuis ? ` ${M.depuis}` : ''}</span>
			{#each vue.annees.slice(0, -1) as a, i (a)}
				<button type="button" aria-pressed={base === i} onclick={() => (choix = i)}>{a}</button>
			{/each}
		</div>
	{/if}
	<div class="ecarts__entete" aria-hidden="true">
		<span></span>
		<span class="ecarts__axe"><span>en baisse</span><span>en hausse</span></span>
		<span class="num">{n > 2 ? `depuis ${vue.annees[base]}` : `${vue.annees[0]}-${derniere}`}</span>
		{#if !compact}<span class="num">{M.entete} {derniere}</span>{/if}
	</div>
	<ul class="ecarts__lignes" aria-hidden="true">
		{#each lignes as l (l.code ?? l.libelle)}
			<li title="{l.libelle} : {l.textes[n - 1]} {unite} {quand(derniere)}, {signe(l.e)} {depuis(vue.annees[base])}">
				<span class="ecarts__nom">{l.libelle}</span>
				<span class="ecarts__piste">
					{#if l.e !== 0}<span class="ecarts__barre" class:moins={l.e < 0} style:width={largeur(l.e)}></span>{/if}
				</span>
				<span class="ecarts__texte num">{signe(l.e)}</span>
				{#if !compact}<span class="ecarts__effectif num">{l.textes[n - 1]}</span>{/if}
			</li>
		{/each}
	</ul>
	{#if vue.total}
		<p class="ecarts__total">
			Ensemble : <b class="num">{vue.total.textes[n - 1]}</b> {unite} {quand(derniere)}, <b class="num">{signe(ecartTotal)}</b> {depuis(vue.annees[base])}.
		</p>
	{/if}
</div>
<Tableau legende={vue.titre} {entetes} lignes={tableau} />

<style>
	.ecarts {
		display: grid;
		gap: 0.4rem;
		margin: 0.5rem 0;
	}
	.ecarts__repere {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		gap: 0.3rem;
		font-size: 0.85rem;
		color: var(--encre-2);
	}
	.ecarts__repere button {
		padding: 0.1rem 0.5rem;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-pilule);
		background: var(--surface);
		color: var(--encre);
		font: inherit;
		font-variant-numeric: tabular-nums;
		cursor: pointer;
	}
	.ecarts__repere button[aria-pressed='true'] {
		border-color: var(--encre);
		background: var(--encre);
		color: var(--surface);
	}
	.ecarts__entete,
	.ecarts__lignes li {
		display: grid;
		grid-template-columns: minmax(7rem, 15rem) minmax(5rem, 1fr) 4.2rem 4.6rem;
		align-items: center;
		gap: 0.5rem;
	}
	.compact .ecarts__entete,
	.compact .ecarts__lignes li {
		grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr) 3.6rem;
		gap: 0.4rem;
	}
	.ecarts__entete {
		font-size: 0.72rem;
		color: var(--encre-2);
	}
	.ecarts__entete > span:nth-child(n + 3) {
		text-align: right;
	}
	.ecarts__axe {
		display: flex;
		justify-content: space-between;
	}
	.ecarts__lignes {
		display: grid;
		gap: 0.15rem;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.ecarts__lignes li {
		padding: 0.15rem 0;
	}
	.ecarts__lignes li:hover {
		background: var(--surface-sourde);
	}
	.ecarts__nom {
		font-size: 0.8rem;
		line-height: 1.2;
	}
	.compact .ecarts__nom {
		font-size: 0.75rem;
	}
	.ecarts__piste {
		position: relative;
		height: 0.75rem;
	}
	.ecarts__piste::before {
		content: '';
		position: absolute;
		top: -0.15rem;
		bottom: -0.15rem;
		left: 50%;
		width: 1px;
		background: var(--donnees-reference);
	}
	.ecarts__barre {
		position: absolute;
		top: 0;
		bottom: 0;
		left: calc(50% + 1px);
		border-radius: 0 4px 4px 0;
		background: var(--donnees-div-plus-2);
	}
	.ecarts__barre.moins {
		left: auto;
		right: calc(50% + 1px);
		border-radius: 4px 0 0 4px;
		background: var(--donnees-div-moins-2);
	}
	.ecarts__texte,
	.ecarts__effectif {
		font-size: 0.8rem;
		text-align: right;
		white-space: nowrap;
	}
	.ecarts__effectif {
		color: var(--encre-2);
	}
	.ecarts__total {
		margin: 0.2rem 0 0;
		font-size: 0.85rem;
	}
	/* Sur un téléphone, l'effectif de la dernière année quitte le graphique (il reste dans le tableau) : la place va
	   aux barres. */
	@media (max-width: 480px) {
		.ecarts__entete,
		.ecarts__lignes li {
			grid-template-columns: minmax(0, 1.15fr) minmax(0, 1fr) 3.6rem;
			gap: 0.4rem;
		}
		.ecarts__effectif,
		.ecarts__entete > span:nth-child(4) {
			display: none;
		}
	}
</style>
