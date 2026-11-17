<script>
	import EspaceAnalyse from '#lib/composants/EspaceAnalyse.svelte';
	let { data } = $props();
</script>

<svelte:head>
	<title>Lire le territoire · Territoires (prototype)</title>
	<meta name="description" content="Toutes les données et tous les indicateurs cartographiés, de la commune à l'intercommunalité et au département, avec leur origine : statistique publique, registre administratif, déclaration. Superposer, comparer, comprendre." />
</svelte:head>

<EspaceAnalyse {...data} />
