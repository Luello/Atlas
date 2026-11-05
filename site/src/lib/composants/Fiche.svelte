<script>
	import Cartouche from './Cartouche.svelte';
	import CarteIndicateur from './CarteIndicateur.svelte';
	import FilAriane from './FilAriane.svelte';
	import PointsSignales from './PointsSignales.svelte';
	import { parTheme } from '../liens.js';

	import { onMount } from 'svelte';

	let { fiche, apres } = $props();
	const themes = $derived(parTheme(fiche.indicateurs));
	// Socle fixe du portrait quand la fiche le fournit (communes), sinon les indicateurs marqués « portrait ».
	const portrait = $derived(
		fiche.portrait ?? fiche.indicateurs.filter((b) => b.portrait).map((b) => ({ ...b, ancre: true }))
	);
	// Arrivée depuis une ancienne commune (RG06) : lu dans l'adresse, côté navigateur seulement.
	let depuis = $state(null);
	onMount(() => {
		depuis = new URLSearchParams(location.search).get('depuis');
	});
	const ETATS_COURTS = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé',
		hors_couverture: 'Hors champ',
		pas_encore_disponible: 'Pas encore disponible',
		sans_objet: 'Sans objet'
	};
</script>

<div class="haut">
	{#if depuis}
		<p class="at-bandeau" role="status">
			{depuis} est une ancienne commune, aujourd'hui rattachée à {fiche.nom}. Les chiffres portent sur la commune
			actuelle.
		</p>
	{/if}
	<FilAriane fil={fiche.fil} />
	<Cartouche {fiche} />
	<nav aria-label="Sur cette fiche">
		<ul class="sur-cette-fiche">
			<li><a href="#en-bref">En bref</a></li>
			{#if fiche.points}<li><a href="#points">Points signalés</a></li>{/if}
			{#each themes as t (t.ancre)}<li><a href="#{t.ancre}">{t.theme}</a></li>{/each}
			{#if fiche.communes}<li><a href="#communes">Communes membres</a></li>{/if}
		</ul>
	</nav>
</div>

<section class="section" id="en-bref" aria-labelledby="titre-en-bref">
	<h2 id="titre-en-bref">En bref</h2>
	<ul class="en-bref">
		{#each portrait as b (b.id)}
			<li>
				{#snippet contenu()}
					<span class="legende">{b.libelle}</span>
					{#if b.etat === 'valeur' || b.etat === 'zero'}
						<span class="chiffre num">{b.valeur_texte} <small>{b.unite}</small></span>
						{#if b.evolution_texte}<span class="legende num">Évolution : {b.evolution_texte}</span>{/if}
					{:else}
						<span class="etat">{ETATS_COURTS[b.etat] ?? b.etat}</span>
					{/if}
				{/snippet}
				{#if b.ancre}<a href="#{b.id}">{@render contenu()}</a>{:else}<div class="sans-lien">{@render contenu()}</div>{/if}
			</li>
		{/each}
	</ul>
</section>

{#if fiche.points}
	<section class="section" id="points" aria-labelledby="titre-points">
		<h2 id="titre-points">Points signalés</h2>
		<PointsSignales points={fiche.points} groupe={fiche.groupe} />
	</section>
{/if}

{#each themes as t (t.ancre)}
	<section class="section" id={t.ancre} aria-labelledby="titre-{t.ancre}">
		<h2 id="titre-{t.ancre}">{t.theme}</h2>
		<div class="grille-indic">
			{#each t.blocs as b (b.id)}<CarteIndicateur bloc={b} />{/each}
		</div>
	</section>
{/each}

{@render apres?.()}

<style>
	.haut {
		padding-top: 20px;
	}
	.haut .at-bandeau {
		margin: 0 0 12px;
	}
	.sans-lien {
		display: flex;
		flex-direction: column;
		gap: 2px;
	}
</style>
