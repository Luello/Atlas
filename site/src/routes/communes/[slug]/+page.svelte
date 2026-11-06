<script>
	import PagePortrait from '#lib/composants/PagePortrait.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} ({t.code.slice(0, 2)}) · portrait de la commune · Territoires (prototype)</title>
	<meta name="description" content="{t.nom} : {t.cartouche.population_texte} habitants. Portrait, thèmes à approfondir, comparaison avec les communes semblables, sources et fiabilité." />
</svelte:head>

<PagePortrait {t} d={data.d} />
