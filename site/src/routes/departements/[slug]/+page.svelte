<script>
	import PagePortrait from '#lib/composants/PagePortrait.svelte';
	import SalleDesCartes from '#lib/composants/SalleDesCartes.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
</script>

<svelte:head>
	<title>{t.nom} · carte et portrait du département · Territoires (prototype)</title>
	<meta name="description" content="{t.nom} : {t.cartouche.nb_communes} communes, {t.cartouche.nb_epci} intercommunalités, {t.cartouche.population_texte} habitants. Carte, portrait, thèmes à approfondir, sources et fiabilité." />
</svelte:head>

<SalleDesCartes {t} d={data.d} />
<PagePortrait {t} d={data.d} />
