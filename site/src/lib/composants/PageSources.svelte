<script>
	import { onMount } from 'svelte';
	import { dateLongue, telechargerCsv } from '../texte.js';

	let { t, d } = $props();
	let copie = $state('');
	let copieCitation = $state('');
	// Citation (F-REU-04) : l'adresse et la date de consultation ne sont connues que dans le navigateur ;
	// la page publiée n'en porte aucune, pour rester identique d'une construction à l'autre (H1).
	let adresse = $state('');
	let consulte = $state('');
	onMount(() => {
		adresse = location.href.replace(/sources\/?$/, '');
		consulte = dateLongue(new Date().toISOString().slice(0, 10));
	});
	const genre = $derived(t.type === 'commune' ? 'commune' : 'intercommunalité');
	const citationTexte = $derived(
		`Territoires (prototype), « ${t.nom} : portrait de la ${genre} », données du ${dateLongue(t.cartouche.mise_a_jour)}` +
			(adresse ? `, ${adresse}, consulté le ${consulte}.` : '.')
	);
	async function copierCitation() {
		try {
			await navigator.clipboard.writeText(citationTexte);
			copieCitation = 'Citation copiée.';
		} catch {
			copieCitation = 'Copie refusée par le navigateur : sélectionnez le texte.';
		}
	}
	const noms = $derived([...new Set(d.sources.filter((s) => s.fichiers.length).map((s) => s.producteur))]);
	const texte = $derived(
		`${d.resume.join(' ')}\n\nSources : ${noms.join(' ; ')}. Données du ${dateLongue(t.cartouche.mise_a_jour)}.`
	);
	async function copier() {
		await navigator.clipboard.writeText(texte);
		copie = 'Texte copié.';
	}
	function exporter() {
		telechargerCsv(
			`${t.slug}.csv`,
			['Thème', 'Indicateur', 'Valeur', 'Unité', 'Période', 'État', 'Fiabilité', 'Source'],
			d.lignes.map((l) => [l.theme, l.libelle, l.valeur, l.unite, l.periode, l.etat, l.fiabilite, l.source])
		);
	}
</script>

<svelte:head>
	<title>Sources et export · {t.nom} · Territoires (prototype)</title>
</svelte:head>

<header class="page-tete">
	<div>
		<h1 class="serif">Sources et export</h1>
		<p class="chapo">Réutiliser cette fiche dans un dossier, et vérifier d'où viennent ses chiffres.</p>
	</div>
</header>

<section class="bloc" aria-labelledby="titre-texte">
	<h2 id="titre-texte">Texte pour un dossier</h2>
	<p class="legende">À copier dans un dossier de subvention ou une note : il cite ses sources.</p>
	<textarea class="texte-dossier" readonly rows="8" aria-labelledby="titre-texte">{texte}</textarea>
	<div class="actions">
		<button class="at-btn at-btn--principal" type="button" onclick={copier}>Copier le texte</button>
		<button class="at-btn at-btn--secondaire" type="button" onclick={exporter}>Télécharger les indicateurs (CSV)</button>
		<button class="at-btn at-btn--discret" type="button" onclick={() => window.print()}>Imprimer</button>
		<span class="legende" role="status">{copie}</span>
	</div>
</section>

<section class="bloc" aria-labelledby="titre-citer">
	<h2 id="titre-citer">Citer cette fiche</h2>
	<p class="legende">Pour une bibliographie ou une note de bas de page. L'adresse de la fiche ne change pas d'un millésime à l'autre : la date des données dit lequel a été consulté.</p>
	<p class="citation serif">{citationTexte}</p>
	<div class="actions">
		<button class="at-btn at-btn--secondaire" type="button" onclick={copierCitation}>Copier la citation</button>
		<span class="legende" role="status">{copieCitation}</span>
	</div>
</section>

<section class="bloc" aria-labelledby="titre-sources">
	<h2 id="titre-sources">Sources de cette fiche</h2>
	<ul class="sources">
		{#each d.sources as s (s.id)}
			<li>
				<b>{s.nom}</b>
				<span class="legende">{s.producteur} · {s.licence}</span>
				<span class="legende">Sert à : {s.indicateurs.join(', ')}.</span>
			</li>
		{/each}
	</ul>
</section>
