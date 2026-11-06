<script>
	import PageComparaison from '#lib/composants/PageComparaison.svelte';
	let { data } = $props();
</script>

<PageComparaison t={data.territoire} d={data.d} />
