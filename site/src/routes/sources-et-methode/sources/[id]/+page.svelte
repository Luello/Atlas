<script>
	import { resolve } from '$app/paths';
	import { lienCentreTheme, lienIndicateur } from '#lib/liens.js';
	import { dateLongue, formaterNombre } from '#lib/texte.js';
	let { data } = $props();
	const s = $derived(data.s);
	const taille = (o) => (o >= 1e6 ? `${formaterNombre(o / 1e6, 1)} Mo` : `${formaterNombre(o / 1e3, 0)} ko`);
</script>

<svelte:head>
	<title>{s.nom} · source · Territoires (prototype)</title>
	<meta name="description" content="{s.nom} ({s.producteur}) : licence, fichiers téléchargés, date, et ce que cette source alimente." />
</svelte:head>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/sources-et-methode') + '/'}>Sources et méthode</a></li>
		<li><span aria-current="page">{s.nom}</span></li>
	</ol>
</nav>

<article class="texte">
	<p class="surtitre">Source · {s.producteur}</p>
	<h1 class="serif">{s.nom}</h1>
	<dl class="fiche-source">
		<dt>Producteur</dt><dd>{s.producteur}</dd>
		<dt>Licence</dt><dd>{s.licence}</dd>
		{#if s.geographie}<dt>Géographie</dt><dd>{s.geographie}</dd>{/if}
		{#if s.secret}<dt>Secret</dt><dd>{s.secret}</dd>{/if}
		{#if s.precision}<dt>Limites et ruptures</dt><dd>{s.precision}</dd>{/if}
		<dt>Téléchargée le</dt><dd>{s.acquis_le ? dateLongue(s.acquis_le) : 'pas encore téléchargée'}</dd>
		<dt>Contrat vérifié</dt><dd>{s.verifiee ? `oui, le ${dateLongue(s.verifie_le)}, sur le fichier réel` : 'non : ses chiffres restent « pas encore disponibles »'}</dd>
		{#if s.page}<dt>Chez le diffuseur</dt><dd><a href={s.page} rel="external noopener">{s.page}</a></dd>{/if}
	</dl>

	{#if s.indicateurs.length}
		<h2>Indicateurs calculés</h2>
		<ul>
			{#each s.indicateurs as i (i.id)}<li>{#if i.slug}<a href={lienIndicateur(i.slug)}>{i.libelle}</a>{:else}{i.libelle}{/if}</li>{/each}
		</ul>
	{/if}
	{#if s.vues.length}
		<h2>Vues détaillées</h2>
		<ul>
			{#each s.vues as v (v.theme + v.titre)}<li><a href={lienCentreTheme(v.theme)}>{data.themes[v.theme] ?? v.theme}</a> : {v.titre}</li>{/each}
		</ul>
	{/if}

	<h2>Fichiers figés</h2>
	{#if s.fichiers.length}
		<p class="legende">L'empreinte SHA-256 permet de vérifier que le fichier n'a pas changé depuis son téléchargement.</p>
		<ul class="fichiers-source">
			{#each s.fichiers as f (f.url ?? f.titre)}
				<li>
					{#if f.url}<a href={f.url} rel="external noopener">{f.titre}</a>{:else}{f.titre}{/if}
					{#if f.taille}<span class="legende num"> · {taille(f.taille)}</span>{/if}
					{#if f.sha256}<br /><code class="legende">{f.sha256}</code>{/if}
				</li>
			{/each}
		</ul>
	{:else}
		<p>Aucun fichier téléchargé : la source n'est pas encore intégrée.</p>
	{/if}
</article>
