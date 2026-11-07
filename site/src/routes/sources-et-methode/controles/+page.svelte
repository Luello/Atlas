<script>
	import { resolve } from '$app/paths';
	import { lienIndicateur } from '#lib/liens.js';
	let { data } = $props();
	const c = $derived(data.c);
	const total = $derived(c.comptes.reduce((n, x) => n + x.n, 0));
</script>

<svelte:head>
	<title>Contrôles et décisions en attente · Territoires (prototype)</title>
	<meta name="description" content="Anomalies repérées automatiquement dans les données, leur explication, et les choix de calcul qui attendent une décision." />
</svelte:head>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/sources-et-methode') + '/'}>Sources et méthode</a></li>
		<li><span aria-current="page">Contrôles</span></li>
	</ol>
</nav>

<header class="page-tete page-tete--seule">
	<div>
		<h1 class="serif">Contrôles et décisions en attente</h1>
		<p class="chapo">
			Ce qui étonne dans les données, avec son explication, et les choix de calcul encore provisoires. Un détecteur ne
			corrige ni ne masque rien : il dit quoi vérifier.
		</p>
	</div>
</header>

<section class="bloc" aria-labelledby="titre-decisions">
	<h2 id="titre-decisions">Décisions en attente</h2>
	<ul class="decisions">
		{#each c.decisions as d, i (i)}
			<li><span class="a-decider">À décider</span><b>{d.indicateur}</b> : {d.texte}</li>
		{/each}
	</ul>
</section>

<section class="bloc" aria-labelledby="titre-anomalies">
	<h2 id="titre-anomalies">Anomalies repérées ({total})</h2>
	<p class="legende">Communes du département. Le détail de chaque commune est sur la fiche de l'indicateur, par ordre alphabétique.</p>
	<div class="defile">
		<table class="at-tableau">
			<caption class="sr-only">Nombre d'anomalies par indicateur et par détecteur</caption>
			<thead><tr><th scope="col">Indicateur</th><th scope="col">Détecteur</th><th scope="col" class="n">Communes</th></tr></thead>
			<tbody>
				{#each c.comptes as x, i (i)}
					<tr>
						<th scope="row"><a href="{lienIndicateur(x.slug)}#titre-anomalies">{x.indicateur}</a></th>
						<td>{x.detecteur}</td>
						<td class="n num">{x.n}</td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
</section>

<section class="bloc" aria-labelledby="titre-detecteurs">
	<h2 id="titre-detecteurs">Les détecteurs</h2>
	<dl class="faits">
		{#each c.detecteurs as d (d.code)}<div><dt>{d.nom}</dt><dd class="normal">{d.principe}</dd></div>{/each}
	</dl>
	<p class="legende">Les seuils de détection sont provisoires : ils figurent parmi les décisions en attente.</p>
</section>
