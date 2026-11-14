<script>
	import KitSubvention from '#lib/composants/KitSubvention.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · dossier de subvention · Territoires (prototype)</title>
	<meta name="description" content="Paragraphe de contexte et tableau d'indicateurs sourcés, prêts à coller dans un dossier de subvention, avec les aides de l'État déjà reçues." />
</svelte:head>

<KitSubvention {t} d={data.d} />
