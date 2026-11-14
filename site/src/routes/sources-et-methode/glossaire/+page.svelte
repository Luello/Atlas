<script>
	import { resolve } from '$app/paths';
	let { data } = $props();
	const ancre = (t) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-');
</script>

<svelte:head>
	<title>Glossaire · Territoires (prototype)</title>
	<meta name="description" content="Les termes employés sur les fiches, définis comme le font leurs producteurs." />
</svelte:head>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/sources-et-methode') + '/'}>Sources et méthode</a></li>
		<li><span aria-current="page">Glossaire</span></li>
	</ol>
</nav>

<article class="texte">
	<h1 class="serif">Glossaire</h1>
	<p class="legende">Définitions reprises des producteurs ; brouillon du prototype, en cours de relecture.</p>
	<ul class="glossaire-index">
		{#each data.termes as t (t.terme)}<li><a href="#{ancre(t.terme)}">{t.terme}</a></li>{/each}
	</ul>
	<dl class="glossaire">
		{#each data.termes as t (t.terme)}
			<dt id={ancre(t.terme)}>{t.terme}</dt>
			<dd>{t.definition} <span class="legende">Définition : {t.producteur}.</span></dd>
		{/each}
	</dl>
</article>
