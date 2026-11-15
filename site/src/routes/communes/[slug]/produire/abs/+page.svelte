<script>
	import KitDocument from '#lib/composants/KitDocument.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
	const qui = $derived(t.type === 'commune' ? 'le CCAS' : 'le CIAS');
</script>

<svelte:head>
	<title>{t.nom} · analyse des besoins sociaux · Territoires (prototype)</title>
	<meta name="description" content="Socle statistique de l'analyse des besoins sociaux : chiffres sourcés partie par partie, export Word, impression et copie." />
</svelte:head>

<KitDocument
	{t}
	d={data.d}
	titre="Analyse des besoins sociaux"
	chapo={`Le socle statistique de l'analyse que ${qui} conduit après chaque renouvellement du conseil : les chiffres de chaque partie, sourcés et datés, prêts à reprendre. Les besoins exprimés, l'offre existante et les orientations restent à écrire par vos soins.`}
	{qui}
	fichier="analyse-des-besoins-sociaux"
/>
