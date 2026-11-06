<script>
	import CarteExplorateur from '#lib/composants/CarteExplorateur.svelte';
	let { data } = $props();
</script>

<svelte:head>
	<title>{data.couche.titre} · carte · Territoires (prototype)</title>
	<meta name="description" content="Carte des communes de Côte-d'Or : {data.couche.titre}." />
</svelte:head>

<CarteExplorateur couche={data.couche} couches={data.couches} themes={data.themes} dimensions={data.dimensions} />
