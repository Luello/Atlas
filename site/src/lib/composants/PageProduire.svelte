<script>
	// Espace « Produire » : les documents d'un territoire, tous tirés des données publiées et sourcés.
	import { lienFiche, lienProduire, lienSources } from '../liens.js';

	let { t } = $props();
	const documents = $derived([
		{ titre: "Fiche d'une page", texte: "L'essentiel du territoire sur une feuille A4, en noir et blanc, à emporter ou à joindre.", href: lienFiche(t.type, t.slug) },
		{ titre: 'Note avant une réunion', texte: 'Repères, élus, programmes et aides reçues sur une page, avec une place pour vos notes.', href: lienProduire(t.type, t.slug, 'reunion') },
		{ titre: 'Dossier de subvention', texte: "Un paragraphe de contexte et un tableau d'indicateurs au choix, sourcés, prêts à coller ; les aides de l'État déjà reçues.", href: lienProduire(t.type, t.slug, 'subvention') },
		...(t.type === 'departement'
			? []
			: [{ titre: 'Analyse des besoins sociaux', texte: `Le socle statistique de l'analyse du ${t.type === 'commune' ? 'CCAS' : 'CIAS'}, partie par partie, sourcé ; à exporter en Word.`, href: lienProduire(t.type, t.slug, 'abs') }]),
		{ titre: "Rapport d'orientation budgétaire", texte: 'Contexte, rétrospective des comptes, dette et aides reçues, sourcés ; les orientations restent à écrire. Export Word.', href: lienProduire(t.type, t.slug, 'rob') },
		{ titre: 'Texte, sources et export', texte: 'Texte pour un dossier, citation de la fiche, annexe des sources, tableau de tous les indicateurs en CSV.', href: lienSources(t.type, t.slug) }
	]);
</script>

<svelte:head>
	<title>Produire · {t.nom} · Territoires (prototype)</title>
	<meta name="description" content="Documents prêts à l'emploi pour {t.nom} : fiche d'une page, note avant une réunion, dossier de subvention, sources et export." />
</svelte:head>

<header class="page-tete">
	<div>
		<h1 class="serif">Produire</h1>
		<p class="chapo">Des documents prêts à l'emploi pour {t.nom}. Chaque chiffre y garde sa source et sa date ; les textes sont composés par des modèles de phrases.</p>
	</div>
</header>

<ul class="tuiles produire">
	{#each documents as d (d.titre)}
		<li>
			<a class="tuile" href={d.href}>
				<span class="tuile__titre">{d.titre}</span>
				<span class="tuile__question">{d.texte}</span>
			</a>
		</li>
	{/each}
</ul>
