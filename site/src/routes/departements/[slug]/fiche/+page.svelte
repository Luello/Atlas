<script>
	import FicheA4 from '#lib/composants/FicheA4.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · fiche d'une page à imprimer · Territoires (prototype)</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<FicheA4 {t} d={data.d} />
