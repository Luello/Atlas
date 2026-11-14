<script>
	import { lienGlossaire, lienSource } from '#lib/liens.js';
	let { data } = $props();
	const sources = $derived(Object.values(data.meta.sources));
	const parSource = $derived(
		Object.fromEntries(sources.map((s) => [s.id, data.meta.indicateurs.filter((i) => i.source === s.id)]))
	);
	const ETATS = [
		['Valeur', 'La donnée existe et peut être publiée.'],
		['Zéro', 'La source compte zéro : ce n’est pas une donnée manquante.'],
		['Secret statistique', 'Le producteur ne publie pas la valeur pour protéger la vie privée ; elle est reprise telle quelle.'],
		['Non diffusé à cette échelle', 'L’effectif est trop faible pour publier une valeur sûre (moins de 20), ou le producteur ne diffuse pas cette donnée pour les communes de moins de 2 000 habitants.'],
		['Hors du champ de la source', 'La source ne couvre pas ce territoire.'],
		['Pas encore disponible', 'La source n’a pas encore été téléchargée ou ses codes n’ont pas encore été vérifiés. Aucune valeur n’est devinée.'],
		['Sans objet', 'L’indicateur n’a pas de sens pour ce territoire.']
	];
</script>

<svelte:head>
	<title>Sources et méthode · Territoires (prototype)</title>
</svelte:head>

<article class="texte">
	<h1 class="serif">Sources, méthode et limites</h1>
	<p>
		Géographie : {data.meta.geographie}. Les données des années antérieures sont rattachées aux communes actuelles
		par la table de passage du code officiel géographique.
	</p>

	<h2>Sources</h2>
	<table class="at-tableau">
		<caption>Sources utilisées par le prototype</caption>
		<thead><tr><th scope="col">Source</th><th scope="col">Producteur</th><th scope="col">Licence</th><th scope="col">Indicateurs</th></tr></thead>
		<tbody>
			{#each sources as s (s.id)}
				<tr>
					<th scope="row"><a href={lienSource(s.id)}>{s.nom}</a>{#if s.fichiers.length}<br /><span class="legende">Fichier figé : {s.fichiers.length}</span>{:else}<br /><span class="legende">Pas encore téléchargée</span>{/if}</th>
					<td>{s.producteur}</td>
					<td>{s.licence}</td>
					<td>{parSource[s.id].map((i) => i.libelle).join(' ; ') || '—'}</td>
				</tr>
			{/each}
		</tbody>
	</table>

	<p>Les termes employés sur les fiches sont définis dans le <a href={lienGlossaire()}>glossaire</a>.</p>

	<h2>Contrôles</h2>
	<p>
		Des détecteurs repèrent les valeurs surprenantes et en donnent l’explication la plus probable ; les choix de calcul encore
		provisoires sont rassemblés au même endroit : <a href="./controles/">contrôles et décisions en attente</a>. Sur chaque
		chiffre, le bouton « ? » montre le calcul réellement fait.
	</p>

	<h2>Vues détaillées et cartes</h2>
	<p>
		Les pages de thème montrent ce que les mêmes fichiers disent de plus : l’évolution dans le temps et le détail
		d’une valeur. Elles suivent les mêmes règles : valeur du producteur reprise telle quelle, secret repris tel quel, rien
		sous 20 cas, fiabilité selon l’effectif.
	</p>
	<p>
		Les cartes utilisent des classes établies sur les communes du département, ou des symboles proportionnels pour les
		effectifs. Un secret ou une valeur non diffusée n’a jamais la couleur d’une valeur. Une carte montre une répartition :
		elle ne classe aucune commune. Contours : data.gouv.fr, d’après Admin Express (IGN), licence ODbL.
	</p>
	<h2>Les sept états d’une donnée</h2>
	<dl class="etats">
		{#each ETATS as [nom, sens] (nom)}<dt>{nom}</dt><dd>{sens}</dd>{/each}
	</dl>

	<h2>Fiabilité</h2>
	<p>
		<b>Fiable</b>, <b>à interpréter avec prudence</b> ou <b>indicatif</b>. Le niveau tient compte de la nature de la
		source et de la taille de l’effectif : pour le recensement, au moins 500 personnes ou logements pour « fiable »,
		de 200 à 499 pour « prudence », moins de 200 pour « indicatif ». Quand deux règles s’appliquent, la plus
		prudente l’emporte.
	</p>

	<h2>Comparaison avec des communes semblables</h2>
	<p>
		Chaque commune est comparée aux communes de sa région qui ont le même niveau de la grille communale de densité (sept
		niveaux) et la même tranche de population. Si ce groupe compte moins de 30 communes, il est élargi à la France. Le
		repère de position n’est affiché que pour un groupe d’au moins 30 valeurs.
	</p>
	<p>
		Les points signalés repèrent les valeurs parmi les 10 % les plus élevées ou les plus faibles du groupe, trois au plus
		par famille. Le site ne publie aucun classement de communes.
	</p>

	<h2>Valeurs des intercommunalités</h2>
	<p>
		Elles sont recalculées à partir des communes : somme pour les effectifs, rapport des sommes pour les taux (jamais une
		moyenne de taux). Quand certaines communes manquent (secret, absence dans la source), la fiche indique sur combien de
		communes la valeur est calculée.
	</p>
</article>

<style>
	.texte {
		max-width: 960px;
		padding: 32px 0;
	}
	.texte > p {
		max-width: var(--largeur-texte);
	}
	h1 {
		font-size: 36px;
		line-height: 42px;
		margin: 0 0 16px;
	}
	h2 {
		margin-top: 32px !important;
	}
	.etats {
		display: grid;
		grid-template-columns: minmax(180px, max-content) 1fr;
		gap: 8px 20px;
		max-width: var(--largeur-texte);
	}
	.etats dt {
		font-weight: 650;
	}
	.etats dd {
		margin: 0;
	}
	.at-tableau th[scope='row'] {
		font-weight: 600;
	}
</style>
