<script>
	import Courbe from './graphiques/Courbe.svelte';
	import Empilees from './graphiques/Empilees.svelte';
	import Intervalles from './graphiques/Intervalles.svelte';
	import Liste from './graphiques/Liste.svelte';
	import Methode from './Methode.svelte';
	import Grille from './graphiques/Grille.svelte';
	import Projets from './graphiques/Projets.svelte';
	import Repartition from './graphiques/Repartition.svelte';

	let { vue, sources } = $props();
	const TITRES = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé à cette échelle',
		hors_couverture: 'Hors du champ de la source',
		zero: 'Aucun cas recensé'
	};
	const source = $derived(sources?.[vue.source]);
	const periode = $derived(vue.periode?.replace('-', ' à '));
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
		{#if vue.type === 'courbe'}<Courbe {vue} />
		{:else if vue.type === 'empilees'}<Empilees {vue} />
		{:else if vue.type === 'repartition'}<Repartition {vue} />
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
		{:else if vue.type === 'faits'}
			<dl class="faits">
				{#each vue.lignes as l (l.libelle)}<div><dt>{l.libelle}</dt><dd>{l.valeur_texte}</dd></div>{/each}
			</dl>
		{/if}
		{#each vue.notes ?? [] as n, i (i)}<p class="legende vue__note">{n}</p>{/each}
		{#if vue.lien}<p class="vue__lien"><a href={vue.lien.url} rel="external noopener">{vue.lien.texte}</a></p>{/if}
	{/if}
	{#if source}
		<p class="vue__source" title={source.nom}>Source : {source.producteur}{#if periode}{' · '}<span class="num">{periode}</span>{/if}</p>
	{/if}
</article>
