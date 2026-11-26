<script>
	import BarresAnnuelles from './graphiques/BarresAnnuelles.svelte';
	import Courbe from './graphiques/Courbe.svelte';
	import Ecarts from './graphiques/Ecarts.svelte';
	import Empilees from './graphiques/Empilees.svelte';
	import Intervalles from './graphiques/Intervalles.svelte';
	import Liste from './graphiques/Liste.svelte';
	import Methode from './Methode.svelte';
	import BoutonCopier from './BoutonCopier.svelte';
	import { citation, normaliser } from '../texte.js';
	import { lienSource } from '../liens.js';
	import { enregistrerPng, enregistrerSvg, imageVue } from '../image.js';
	import Grille from './graphiques/Grille.svelte';
	import CarteQuartiers from './graphiques/CarteQuartiers.svelte';
	import Projets from './graphiques/Projets.svelte';
	import Repartition from './graphiques/Repartition.svelte';

	let { vue, sources, territoire = null, miseAJour = null } = $props();
	const TITRES = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé à cette échelle',
		hors_couverture: 'Hors du champ de la source',
		zero: 'Aucun cas recensé',
		pas_encore_disponible: 'Pas encore disponible'
	};
	const source = $derived(sources?.[vue.source]);
	const periode = $derived(vue.periode?.replace('-', ' à '));
	// Seule la lecture en une phrase se copie : un tableau collé hors de la page perdrait son sens.
	const aCopier = $derived(
		territoire && source && vue.lecture
			? citation({ texte: `${vue.titre} (${territoire}) : ${vue.lecture}`, source, periode: vue.periode, miseAJour })
			: null
	);
	// Image d'un graphique (F-REU-05) : seulement pour les graphiques, calculée au clic.
	const AVEC_IMAGE = ['courbe', 'empilees', 'repartition', 'barres_annuelles'];
	let zone = $state();
	function exporter(format) {
		const image = imageVue(vue, zone, {
			territoire,
			citationSource: citation({ texte: '', source, periode: vue.periode, miseAJour }).trim()
		});
		const nom = `${normaliser(territoire ?? '').replace(/[^a-z0-9]+/g, '-')}-${vue.id}`;
		(format === 'png' ? enregistrerPng : enregistrerSvg)(nom, image);
	}
</script>

<article class="vue" id="vue-{vue.id}" aria-labelledby="titre-vue-{vue.id}">
	<div class="vue__tete">
		<h3 id="titre-vue-{vue.id}">{vue.titre}</h3>
		{#if vue.methode?.length}<Methode id="vue-{vue.id}" titre={vue.titre} lignes={vue.methode} />{/if}
	</div>
	{#each vue.alertes ?? [] as a, i (i)}<p class="anomalie" role="note"><span aria-hidden="true">!</span>{a}</p>{/each}
	{#if vue.type === 'etat'}
		<p class={vue.etat === 'secret' ? 'at-secret' : 'vue__etat'}>
			<b>{TITRES[vue.etat] ?? vue.etat}.</b>
			{vue.raison}
		</p>
	{:else}
		{#if vue.lecture}<p class="vue__lecture">{vue.lecture}</p>{/if}
		{#if AVEC_IMAGE.includes(vue.type)}
			<div bind:this={zone}>
				{#if vue.type === 'courbe'}<Courbe {vue} />{:else if vue.type === 'empilees'}<Empilees {vue} />{:else if vue.type === 'barres_annuelles'}<BarresAnnuelles {vue} />{:else}<Repartition {vue} />{/if}
			</div>
		{:else if vue.type === 'ecarts'}<Ecarts {vue} />
		{:else if vue.type === 'intervalles'}<Intervalles {vue} />
		{:else if vue.type === 'liste'}<Liste {vue} />
		{:else if vue.type === 'projets'}<Projets {vue} />
		{:else if vue.type === 'presence'}
			<ul class="presence">
				{#each vue.lignes as l (l.libelle)}
					<li class:absent={!l.present}>
						<span aria-hidden="true">{l.present ? '✓' : '–'}</span>
						{l.libelle}
						<b class="num">{l.present ? l.valeur_texte : 'absent'}</b>
					</li>
				{/each}
			</ul>
		{:else if vue.type === 'grille'}<Grille {vue} />
		{:else if vue.type === 'carte_quartiers'}<CarteQuartiers {vue} />
		{:else if vue.type === 'faits'}
			<dl class="faits">
				{#each vue.lignes as l (l.libelle)}<div><dt>{l.libelle}</dt><dd>{l.valeur_texte}</dd></div>{/each}
			</dl>
		{/if}
		{#each vue.notes ?? [] as n, i (i)}<p class="legende vue__note">{n}</p>{/each}
		{#if vue.lien}<p class="vue__lien"><a href={vue.lien.url} rel="external noopener">{vue.lien.texte}</a></p>{/if}
	{/if}
	{#if source}
		<p class="vue__source">Source : <a href={lienSource(vue.source)} title={source.nom}>{source.producteur}</a>{#if periode}{' · '}<span class="num">{periode}</span>{/if}{#if aCopier}{' · '}<BoutonCopier texte={aCopier} sujet={vue.titre} />{/if}{#if territoire && AVEC_IMAGE.includes(vue.type)}{' · '}<span class="vue__image">Image :
				<button type="button" onclick={() => exporter('svg')} aria-label="Enregistrer le graphique « {vue.titre} » en SVG">SVG</button>
				<button type="button" onclick={() => exporter('png')} aria-label="Enregistrer le graphique « {vue.titre} » en PNG">PNG</button></span>{/if}</p>
	{/if}
</article>
