<script>
	import PageTheme from '#lib/composants/PageTheme.svelte';
	let { data } = $props();
</script>

<PageTheme t={data.territoire} d={data.d} />
