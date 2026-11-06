<script>
	import PagePortrait from '#lib/composants/PagePortrait.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · portrait de l'intercommunalité · Territoires (prototype)</title>
	<meta name="description" content="{t.nom} : {t.cartouche.nb_communes} communes, {t.cartouche.population_texte} habitants. Portrait, thèmes à approfondir, sources et fiabilité." />
</svelte:head>

<PagePortrait {t} d={data.d} />
