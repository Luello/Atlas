<script>
	import PageSources from '#lib/composants/PageSources.svelte';
	let { data } = $props();
</script>

<PageSources t={data.territoire} d={data.d} />
