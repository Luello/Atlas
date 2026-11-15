<script>
	import KitDocument from '#lib/composants/KitDocument.svelte';
	let { data } = $props();
	const t = $derived(data.territoire);
	const seuil = $derived(
		t.type === 'commune'
			? " Pour une commune, le débat d'orientation budgétaire est obligatoire à partir de 3 500 habitants (article L2312-1 du code général des collectivités territoriales)."
			: ''
	);
</script>

<svelte:head>
	<title>{t.nom} · rapport d'orientation budgétaire · Territoires (prototype)</title>
	<meta name="description" content="Socle du rapport d'orientation budgétaire : contexte, rétrospective des comptes, dette et aides de l'État reçues, sourcés ; export Word, impression et copie." />
</svelte:head>

<KitDocument
	{t}
	d={data.d}
	titre="Rapport d'orientation budgétaire"
	chapo={`Le socle chiffré du rapport présenté avant le vote du budget : contexte, rétrospective des comptes publiés, dette et aides de l'État reçues, sourcés et datés. Les orientations, les hypothèses et la programmation restent à écrire par vos soins.${seuil}`}
	qui="la collectivité"
	fichier="rapport-d-orientation-budgetaire"
/>
