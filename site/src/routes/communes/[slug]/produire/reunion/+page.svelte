<script>
	import NoteReunion from '#lib/composants/NoteReunion.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · note avant une réunion · Territoires (prototype)</title>
	<meta name="robots" content="noindex" />
</svelte:head>

<NoteReunion {t} d={data.d} />
