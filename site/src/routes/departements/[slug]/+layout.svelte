<script>
	import CoquilleTerritoire from '#lib/composants/CoquilleTerritoire.svelte';
	let { data, children } = $props();
</script>

<CoquilleTerritoire t={data.territoire}>{@render children()}</CoquilleTerritoire>
