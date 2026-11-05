<script>
	import { resolve } from '$app/paths';
	import { lienTerritoire } from '../liens.js';
	let { fiche } = $props();
	const c = $derived(fiche.cartouche);
	const date = (iso) =>
		iso ? new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(iso)) : null;
</script>

<header class="at-cartouche">
	<div>
		<p class="surtitre">{c.surtitre}</p>
		<h1>{fiche.nom}</h1>
		<p class="at-cartouche__meta">
			<span><b class="num">{c.population_texte}</b> habitants <span class="legende">(population de référence {c.population_millesime})</span></span>
			{#if fiche.type === 'commune'}
				<span>Code officiel <b class="num">{fiche.code}</b></span>
				{#if c.codes_postaux?.length}
					<span>{c.codes_postaux.length > 1 ? 'Codes postaux' : 'Code postal'} <b class="num">{c.codes_postaux.join(', ')}</b></span>
				{/if}
				{#if fiche.epci}
					<span>Intercommunalité <a href={lienTerritoire('epci', fiche.epci.slug)}>{fiche.epci.nom}</a></span>
				{:else}
					<span>Sans intercommunalité</span>
				{/if}
				{#if c.niveau_densite}<span>Grille de densité : <b>{c.niveau_densite}</b></span>{/if}
			{:else}
				<span><b class="num">{c.nb_communes}</b> communes</span>
				<span>Numéro SIREN <b class="num">{fiche.code}</b></span>
				{#if c.a_cheval}<span>Territoire sur plusieurs départements : {c.departements.join(', ')}</span>{/if}
			{/if}
		</p>
		{#if c.anciennes?.length}
			<p class="groupe">
				{c.anciennes.length > 1 ? 'Anciennes communes' : 'Ancienne commune'} :
				{c.anciennes.map((a) => `${a.nom} (${a.type})`).join(', ')}
			</p>
		{/if}
		{#if fiche.groupe}
			<p class="groupe">
				Comparée aux communes semblables : <b>{fiche.groupe.toLowerCase()}</b>
				{#if fiche.groupe_lien}
					(<a href={resolve('/groupes/[slug]', { slug: fiche.groupe_lien })}>les {fiche.groupe_taille} communes du groupe</a>,
					<a href="#comparer">comment il est formé</a>)
				{:else}
					(<a href="#comparer">comment ce groupe est formé</a>)
				{/if}
			</p>
		{/if}
		{#if c.mise_a_jour}<p class="groupe legende">Données mises à jour le {date(c.mise_a_jour)}</p>{/if}
	</div>
</header>

<style>
	.at-cartouche {
		grid-template-columns: 1fr;
	}
	p {
		margin: 0;
	}
	.groupe {
		margin-top: 10px;
		font-size: 15px;
		color: var(--encre-2);
	}
</style>
