<script>
	import { lienIndicateur, lienSource } from '../liens.js';
	import { citation } from '../texte.js';
	import BoutonCopier from './BoutonCopier.svelte';
	import BadgeFiabilite from './BadgeFiabilite.svelte';
	import Methode from './Methode.svelte';
	import RepereDePosition from './RepereDePosition.svelte';

	let { bloc, territoire, miseAJour } = $props();
	const AVEC_VALEUR = ['valeur', 'zero'];
	const TITRES_ETAT = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé à cette échelle',
		hors_couverture: 'Hors du champ de la source',
		pas_encore_disponible: 'Pas encore disponible',
		sans_objet: 'Sans objet'
	};
	const aValeur = $derived(AVEC_VALEUR.includes(bloc.etat));
	const anomalies = $derived(bloc.anomalies ?? []);
	// Une anomalie qui remplace déjà la raison affichée n'est pas répétée sous la valeur.
	// Une valeur copiée garde sa phrase ; un état se dit en clair, jamais comme un zéro.
	const aCopier = $derived(
		citation({
			texte: aValeur && bloc.phrase
				? bloc.phrase
				: `${bloc.libelle} (${territoire}) : ${(TITRES_ETAT[bloc.etat] ?? bloc.etat).toLowerCase()}.${bloc.phrase_etat && bloc.etat !== 'pas_encore_disponible' ? ` ${bloc.phrase_etat}` : ''}`,
			source: bloc.source,
			periode: bloc.periode,
			miseAJour,
			territoire
		})
	);
	const visibles = $derived(anomalies.filter((a) => a.niveau === 'attention' && !bloc.raisons.includes(a.texte)));
</script>

<article class="at-indic" class:at-indic--secret={!aValeur} id={bloc.id} aria-labelledby="titre-{bloc.id}">
	<div class="at-indic__tete">
		<h3 class="at-indic__titre" id="titre-{bloc.id}"><a href={lienIndicateur(bloc.fiche)}>{bloc.libelle}</a></h3>
		<span class="at-indic__outils">
			{#if aValeur}<BadgeFiabilite niveau={bloc.fiabilite} mot={bloc.fiabilite_mot} />{/if}
			{#if bloc.methode}
				<Methode id={bloc.id} titre={bloc.libelle} calcul={bloc.methode.calcul} choix={bloc.methode.choix} regles={bloc.methode.regles} {anomalies} />
			{/if}
		</span>
	</div>
	{#each visibles as a, i (i)}<p class="anomalie" role="note"><span aria-hidden="true">!</span>{a.texte}</p>{/each}

	{#if aValeur}
		<p class="at-indic__valeur num">
			{bloc.valeur_texte}<span class="at-indic__unite">{bloc.unite}</span>
		</p>
		<p class="at-indic__phrase">{bloc.phrase ?? bloc.phrase_etat}</p>
		{#if bloc.comparaison}
			<RepereDePosition valeur={bloc.valeur} comparaison={bloc.comparaison} />
		{:else if bloc.comparaison_masquee}
			<p class="legende">{bloc.comparaison_masquee}</p>
		{/if}
		{#if bloc.references.length}
			<dl class="references">
				{#each bloc.references as r (r.niveau)}
					<div><dt>{r.nom}</dt><dd class="num">{r.valeur_texte ?? '—'}</dd></div>
				{/each}
			</dl>
		{/if}
		{#if bloc.raisons.length}
			<ul class="notes legende">
				{#each bloc.raisons as raison, i (i)}<li>{raison}</li>{/each}
			</ul>
		{/if}
	{:else}
		<p class="at-indic__valeur">{TITRES_ETAT[bloc.etat] ?? bloc.etat}</p>
		{#if bloc.phrase_etat && bloc.etat !== 'pas_encore_disponible'}
			<p class={bloc.etat === 'secret' ? 'at-secret' : 'at-indic__phrase'}>{bloc.phrase_etat}</p>
		{/if}
		{#if bloc.raisons.length}
			<details class="legende">
				<summary>Pourquoi ?</summary>
				<ul class="notes">
					{#each bloc.raisons as raison, i (i)}<li>{raison}</li>{/each}
				</ul>
			</details>
		{/if}
	{/if}

	<p class="at-indic__pied">
		<span>Source : <a href={lienSource(bloc.source.id)} title={bloc.source.nom}>{bloc.source.producteur}</a></span>
		{#if bloc.periode}<span class="num">{bloc.periode}</span>{/if}
		{#if territoire && bloc.etat !== 'pas_encore_disponible'}<span class="pied__copier"><BoutonCopier texte={aCopier} sujet={bloc.libelle} /></span>{/if}
	</p>
</article>

<style>
	.at-indic__pied {
		flex-wrap: wrap;
	}
	.pied__copier {
		flex-basis: 100%;
	}
	.at-indic p {
		margin: 0;
	}
	.at-indic__titre a {
		color: var(--encre);
		text-decoration: none;
	}
	.at-indic__titre a:hover {
		color: var(--action);
		text-decoration: underline;
	}
	.references {
		display: flex;
		flex-wrap: wrap;
		gap: 2px 14px;
		margin: 0;
		font-size: 13px;
		color: var(--encre-2);
	}
	.references div {
		display: flex;
		gap: 4px;
	}
	.references dt::after {
		content: ' :';
	}
	.references dd {
		margin: 0;
		color: var(--encre);
		font-weight: 600;
	}
	.notes {
		margin: 4px 0 0;
		padding-left: 18px;
	}
	details summary {
		cursor: pointer;
		color: var(--action);
		min-height: 24px;
	}
</style>
