<script>
	import PagePortrait from '#lib/composants/PagePortrait.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · thèmes et portrait de l'intercommunalité · Territoires (prototype)</title>
	<meta name="description" content="{t.nom} : ce qui distingue le territoire, les thèmes à approfondir, sources et fiabilité." />
</svelte:head>

<PagePortrait {t} d={data.d} />
