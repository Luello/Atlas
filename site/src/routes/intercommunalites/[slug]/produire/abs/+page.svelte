<script>
	import KitABS from '#lib/composants/KitABS.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · analyse des besoins sociaux · Territoires (prototype)</title>
	<meta name="description" content="Socle statistique de l'analyse des besoins sociaux : chiffres sourcés partie par partie, export Word, impression et copie." />
</svelte:head>

<KitABS {t} d={data.d} />
