<script>
	import PagePortrait from '#lib/composants/PagePortrait.svelte';
	import SalleDesCartes from '#lib/composants/SalleDesCartes.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} ({t.code.slice(0, 2)}) · carte et portrait de la commune · Territoires (prototype)</title>
	<meta name="description" content="{t.nom} : {t.cartouche.population_texte} habitants. Carte, portrait, thèmes à approfondir, comparaison avec les communes semblables, sources et fiabilité." />
</svelte:head>

<SalleDesCartes {t} d={data.d} />
<PagePortrait {t} d={data.d} />
