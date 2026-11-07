<script>
	import { lienApercu, lienCarte } from '#lib/liens.js';
	let { data } = $props();
</script>

<svelte:head>
	<title>Cartes de {data.departement.nom} · Territoires (prototype)</title>
	<meta name="description" content="Cartes des {data.departement.nom} par indicateur : aplats par classes, symboles proportionnels, secret signalé." />
</svelte:head>

<section class="section">
	<h1 class="serif titre-page">Lire le territoire en cartes</h1>
	<p class="chapo">Chaque indicateur sur les 698 communes de {data.departement.nom}. Une carte montre une répartition : elle ne classe personne.</p>
</section>

{#each data.groupes as g (g.slug)}
	<section class="section" aria-labelledby="carte-{g.slug}">
		<h2 id="carte-{g.slug}">{g.theme}</h2>
		<ul class="atlas">
			{#each g.couches as c (c.slug)}
				<li>
					<a href={lienCarte(c.slug)}>
						<img src={lienApercu(c.slug)} alt="" loading="lazy" width={data.dimensions.largeur} height={data.dimensions.hauteur} />
						<span class="atlas__titre">{c.titre}</span>
						<span class="legende">{c.unite}{c.periode ? ` · ${c.periode.replace('-', ' à ')}` : ''}</span>
						<span class="source-ligne">Source : {c.source}</span>
					</a>
				</li>
			{/each}
		</ul>
	</section>
{/each}

<p class="legende attribution">Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL.</p>
