<script>
	import { resolve } from '$app/paths';
	import Recherche from '#lib/composants/Recherche.svelte';
	import { lienApercu, lienCarte, lienCentreTheme, lienTerritoire } from '#lib/liens.js';
	import { formaterNombre } from '#lib/texte.js';

	let { data } = $props();
	const disponibles = $derived(data.themes.filter((t) => t.disponible));
	const aVenir = $derived(data.themes.filter((t) => !t.disponible));
	const EXEMPLES = [
		{ nom: 'Dijon', href: lienTerritoire('commune', '21231-dijon') },
		{ nom: 'Montbard', href: lienTerritoire('commune', '21425-montbard') },
		{ nom: 'Logement', href: lienCentreTheme('logement') }
	];
</script>

<svelte:head>
	<title>Comprendre un territoire de {data.departement.nom} · Territoires (prototype)</title>
	<meta name="description" content="Portraits des communes et intercommunalités de {data.departement.nom}, thèmes à approfondir, indicateurs, sources et fiabilité." />
</svelte:head>

<section class="une">
	<div>
		<p class="surtitre">Prototype · {data.departement.nom}</p>
		<h1 class="serif">Comprendre son territoire, chiffres à l'appui</h1>
		<p class="chapo">
			Chaque commune et chaque intercommunalité, thème par thème, comparée à des territoires semblables. Chaque chiffre
			avec sa source, son millésime et sa fiabilité.
		</p>
		<Recherche ident="recherche-accueil" />
		<noscript><p>Sans JavaScript, utilisez la <a href={resolve('/communes') + '/'}>liste des territoires</a>.</p></noscript>
		<p class="exemples">
			<span class="legende">Par exemple :</span>
			{#each EXEMPLES as e (e.nom)}<a class="at-puce" href={e.href}>{e.nom}</a>{/each}
		</p>
	</div>
	<dl class="chiffres-une">
		<div><dt>Communes</dt><dd class="num">{formaterNombre(data.nbCommunes)}</dd></div>
		<div><dt>Intercommunalités</dt><dd class="num">{data.epci.length}</dd></div>
		<div><dt>Thèmes approfondis</dt><dd class="num">{disponibles.length} <small>sur {data.themes.length}</small></dd></div>
		<div><dt>Indicateurs calculés</dt><dd class="num">{data.nbCalcules} <small>sur {data.nbIndicateurs}</small></dd></div>
	</dl>
</section>

<section class="section" aria-labelledby="titre-entrer">
	<h2 id="titre-entrer">Trois façons d'entrer</h2>
	<p class="chapo-court">Partez d'un territoire, d'un thème ou d'un indicateur : vous arrivez aux mêmes chiffres.</p>
	<ol class="entrees">
		<li>
			<h3>Un territoire</h3>
			<p>Le portrait d'une commune ou d'une intercommunalité, puis chacun de ses thèmes en détail.</p>
			<a href={resolve('/communes') + '/'}>Parcourir les territoires</a>
		</li>
		<li>
			<h3>Un thème</h3>
			<p>Le logement, le foncier, la santé : ce que disent les données à l'échelle du département.</p>
			<a href="#titre-themes">Choisir un thème</a>
		</li>
		<li>
			<h3>Un indicateur</h3>
			<p>Sa définition, son calcul, ses sources et sa valeur dans chaque commune, à télécharger.</p>
			<a href={resolve('/indicateurs') + '/'}>Ouvrir le catalogue</a>
		</li>
	</ol>
</section>

<section class="section" aria-labelledby="titre-themes">
	<h2 id="titre-themes">Les thèmes</h2>
	<ul class="tuiles">
		{#each disponibles as t (t.slug)}
			<li>
				<a class="tuile" href={lienCentreTheme(t.slug)}>
					<span class="tuile__titre">{t.theme}</span>
					<span class="tuile__question">{t.question}</span>
				</a>
			</li>
		{/each}
	</ul>
	<div class="avenir">
		<p><b>À venir.</b> Ces thèmes sont définis, mais leurs sources ne sont pas encore intégrées.</p>
		<ul>
			{#each aVenir as t (t.slug)}<li><a class="at-puce" href={lienCentreTheme(t.slug)}>{t.theme}</a></li>{/each}
		</ul>
	</div>
</section>

<section class="section" aria-labelledby="titre-cartes">
	<div class="titre-lien">
		<h2 id="titre-cartes">Lire le territoire en cartes</h2>
		<a href={resolve('/cartes') + '/'}>Toutes les cartes</a>
	</div>
	<ul class="atlas">
		{#each data.cartes as c (c.slug)}
			<li>
				<a href={lienCarte(c.slug)}>
					<img src={lienApercu(c.slug)} alt="" loading="lazy" width={data.dimensions.largeur} height={data.dimensions.hauteur} />
					<span class="atlas__titre">{c.titre}</span>
					<span class="legende">{c.unite}</span>
					<span class="source-ligne">Source : {c.source}</span>
				</a>
			</li>
		{/each}
	</ul>
	<p class="legende attribution">Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL.</p>
</section>

<section class="section" aria-labelledby="titre-epci">
	<h2 id="titre-epci">Les {data.epci.length} intercommunalités</h2>
	<ul class="liste-epci">
		{#each data.epci as e (e.s)}
			<li>
				<a href={lienTerritoire('epci', e.s)}>{e.n}</a>
				<span class="legende num">{formaterNombre(e.p)} habitants</span>
			</li>
		{/each}
	</ul>
</section>

<section class="section" aria-labelledby="titre-verifier">
	<h2 id="titre-verifier">Des chiffres que l'on peut vérifier</h2>
	<div class="preuves">
		<div><h3>Sources publiques</h3><p>{data.sources} sources ouvertes de l'INSEE, des ministères et d'agences publiques. Chaque chiffre cite la sienne.</p></div>
		<div><h3>Fiabilité affichée</h3><p>Fiable, à interpréter avec prudence ou indicatif : la raison est toujours donnée, et un secret reste un secret.</p></div>
		<div><h3>Méthode publique</h3><p>Comparaisons et points signalés suivent des règles écrites. <a href={resolve('/sources-et-methode') + '/'}>Aucun classement public de communes.</a></p></div>
	</div>
</section>
