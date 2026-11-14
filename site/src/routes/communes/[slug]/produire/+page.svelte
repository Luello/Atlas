<script>
	import PageProduire from '#lib/composants/PageProduire.svelte';
	let { data } = $props();
</script>

<PageProduire t={data.territoire} />
