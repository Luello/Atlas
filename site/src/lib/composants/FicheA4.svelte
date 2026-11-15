<script>
	// Fiche d'une page à emporter en réunion (F-DOC-01, F-RDV-02) : gabarit A4 lisible en noir et blanc.
	// Tous les textes viennent des modèles de phrases de la fiche ; rien n'est composé ici.
	import { lienTerritoire } from '../liens.js';
	import '../styles/documents.css';
	import { dateLongue } from '../texte.js';

	let { t, d } = $props();
	const c = $derived(t.cartouche);
	const ETATS = {
		secret: 'secret statistique',
		non_diffuse_maille: 'non diffusé',
		hors_couverture: 'hors champ',
		pas_encore_disponible: 'pas encore disponible',
		sans_objet: 'sans objet'
	};
	// Élision devant une voyelle : « fiche d'Agencourt », « fiche de Montbard ».
	const de = (nom) => (/^[aeiouyàâéèêîôû]/i.test(nom) ? `d'${nom}` : `de ${nom}`);
	const valeur = (l) =>
		l.etat === 'valeur' || l.etat === 'zero' ? `${l.valeur_texte}${l.unite ? ` ${l.unite}` : ''}` : (ETATS[l.etat] ?? l.etat);
</script>

<div class="fiche-a4__outils">
	<p class="legende">Fiche d'une page, pour l'impression ou un PDF (« Imprimer », puis « Enregistrer au format PDF »).</p>
	<button type="button" class="at-btn at-btn--principal" onclick={() => window.print()}>Imprimer</button>
	<a href={lienTerritoire(t.type, t.slug)}>Retour au portrait</a>
</div>

<article class="fiche-a4" aria-labelledby="titre-fiche">
	<header class="fiche-a4__tete">
		<p class="fiche-a4__surtitre">{c.surtitre}</p>
		<h1 id="titre-fiche" class="serif">{t.nom}</h1>
		<p class="fiche-a4__meta">
			<span><b class="num">{c.population_texte}</b> habitants ({c.population_millesime})</span>
			{#if t.type === 'commune'}
				<span>Code officiel <b class="num">{t.code}</b></span>
				{#if c.codes_postaux?.length}<span>{c.codes_postaux.length > 1 ? 'Codes postaux' : 'Code postal'} <b class="num">{c.codes_postaux.join(', ')}</b></span>{/if}
				{#if c.niveau_densite}<span>{c.niveau_densite}</span>{/if}
			{:else if t.type === 'departement'}
				<span><b class="num">{c.nb_communes}</b> communes</span>
				<span><b class="num">{c.nb_epci}</b> intercommunalités</span>
			{:else}
				<span><b class="num">{c.nb_communes}</b> communes</span>
				<span>SIREN <b class="num">{t.code}</b></span>
			{/if}
			{#if c.mise_a_jour}<span>Données du {dateLongue(c.mise_a_jour)}</span>{/if}
		</p>
	</header>

	<section aria-labelledby="fa4-bref">
		<h2 id="fa4-bref">En bref</h2>
		<p class="serif">{d.resume.join(' ')}</p>
	</section>

	{#if d.quiVitIci.length}
		<section aria-labelledby="fa4-qui">
			<h2 id="fa4-qui">Qui vit ici</h2>
			<ul>
				{#each d.quiVitIci as phrase, i (i)}<li>{phrase}</li>{/each}
			</ul>
		</section>
	{/if}

	<section aria-labelledby="fa4-chiffres">
		<h2 id="fa4-chiffres">Chiffres clés par thème</h2>
		<p class="fiche-a4__note">Pour chaque indicateur (année de la donnée entre parenthèses) : valeur {t.type === 'commune' ? 'de la commune' : t.type === 'departement' ? 'du département' : "de l'intercommunalité"}{#if t.type !== 'departement'}, puis, en gris, la valeur départementale ({d.departement}) en repère{/if}.</p>
		<div class="fiche-a4__themes">
			{#each d.themes as th (th.theme)}
				<table class="fiche-a4__table">
					<caption>{th.theme}</caption>
					<colgroup><col /><col class="fiche-a4__col-valeur" />{#if t.type !== 'departement'}<col class="fiche-a4__col-dep" />{/if}</colgroup>
					<tbody>
						{#each th.lignes as l (l.id)}
							<tr>
								<th scope="row">{l.libelle}{#if l.periode}{' '}<small class="num">({l.periode.replace('-', '–')})</small>{/if}</th>
								<td class="n num">{valeur(l)}</td>
								{#if t.type !== 'departement'}<td class="n num fiche-a4__dep">{l.departement ?? '—'}</td>{/if}
							</tr>
						{/each}
					</tbody>
				</table>
			{/each}
		</div>
	</section>

	<footer class="fiche-a4__pied">
		<p><b>Sources :</b> {d.producteurs.join(' ; ')}.</p>
		<p>
			Textes composés par des modèles de phrases à partir des données publiques, sans valeur estimée. Détail, méthode
			et fiabilité de chaque chiffre : fiche {de(t.nom)} dans Territoires (prototype).
		</p>
	</footer>
</article>
