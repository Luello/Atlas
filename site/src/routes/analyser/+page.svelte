<script>
	import EspaceAnalyse from '#lib/composants/EspaceAnalyse.svelte';
	let { data } = $props();
</script>

<svelte:head>
	<title>Analyser le territoire · Territoires (prototype)</title>
	<meta name="description" content="Carte d'analyse de la Côte-d'Or par dimension : population, cohésion sociale, économie, habitat, environnement, institutions. Superposer, comparer, comprendre." />
</svelte:head>

<EspaceAnalyse {...data} />
