<script>
	// Note avant une réunion (ancienne fiche « rendez-vous », F-RDV-01 recentrée sur les collectivités) : une page
	// A4 en noir et blanc. Tout vient des fiches publiées ; aucun texte n'est composé ici.
	import { lienProduire } from '../liens.js';
	import '../styles/documents.css';
	import { dateLongue } from '../texte.js';

	let { t, d } = $props();
	const c = $derived(t.cartouche);
	const ETATS = { secret: 'secret statistique', non_diffuse_maille: 'non diffusé', hors_couverture: 'hors champ', sans_objet: 'sans objet' };
	const valeur = (l) =>
		l.valeur_texte !== null && l.valeur_texte !== undefined ? `${l.valeur_texte}${l.unite ? ` ${l.unite}` : ''}` : (ETATS[l.etat] ?? '—');
	const niveau = $derived(t.type === 'commune' ? 'Commune' : t.type === 'epci' ? 'Intercommunalité' : 'Département');
</script>

<div class="fiche-a4__outils">
	<p class="legende">Note avant une réunion, à imprimer sur une page (« Imprimer », puis « Enregistrer au format PDF » pour un PDF).</p>
	<button type="button" class="at-btn at-btn--principal" onclick={() => window.print()}>Imprimer</button>
	<a href={lienProduire(t.type, t.slug)}>Retour à « Produire »</a>
</div>

<article class="fiche-a4 rdv" aria-labelledby="titre-note">
	<header class="fiche-a4__tete">
		<p class="fiche-a4__surtitre">Note avant une réunion · {c.surtitre}</p>
		<h1 id="titre-note" class="serif">{t.nom}</h1>
		<p class="fiche-a4__meta">
			<span><b class="num">{c.population_texte}</b> habitants ({c.population_millesime})</span>
			<span>{niveau} · code <b class="num">{t.code}</b></span>
			{#if c.mise_a_jour}<span>Données du {dateLongue(c.mise_a_jour)}</span>{/if}
		</p>
		<p class="rdv__champs">Date : ........................ Objet : ...................................................................</p>
	</header>

	<section aria-labelledby="note-bref">
		<h2 id="note-bref">En bref</h2>
		<p class="serif">{d.resume.join(' ')}</p>
		{#if d.quiVitIci.length}<ul>{#each d.quiVitIci as ph, i (i)}<li>{ph}</li>{/each}</ul>{/if}
	</section>

	<div class="rdv__colonnes">
		<section aria-labelledby="note-reperes">
			<h2 id="note-reperes">Repères</h2>
			<table class="fiche-a4__table">
				<caption class="sr-only">Repères de {t.nom}, valeur départementale en gris</caption>
				<colgroup><col /><col class="fiche-a4__col-valeur" /><col class="fiche-a4__col-dep" /></colgroup>
				<tbody>
					{#each d.reperes as l (l.id)}
						<tr>
							<th scope="row">{l.libelle}{#if l.periode}{' '}<small class="num">({l.periode.replace('-', '–')})</small>{/if}</th>
							<td class="n num">{valeur(l)}</td>
							<td class="n num fiche-a4__dep">{t.type === 'departement' ? '' : (l.departement ?? '—')}</td>
						</tr>
					{/each}
				</tbody>
			</table>
			{#if t.type !== 'departement'}<p class="fiche-a4__note">En gris : valeur de {d.departement}.</p>{/if}
		</section>

		<section aria-labelledby="note-elus">
			<h2 id="note-elus">Élus et programmes</h2>
			{#if d.elus.length || d.programmes.length}
				<dl class="rdv__faits">
					{#each d.elus as l (l.libelle)}<dt>{l.libelle}</dt><dd>{l.valeur_texte}</dd>{/each}
					{#each d.programmes as l (l.libelle)}<dt>{l.libelle}</dt><dd>{l.valeur_texte}</dd>{/each}
				</dl>
			{:else}
				<p class="fiche-a4__note">Le Répertoire national des élus ne renseigne pas l'exécutif de ce territoire.</p>
			{/if}
		</section>
	</div>

	<section aria-labelledby="note-aides">
		<h2 id="note-aides">Aides d'investissement de l'État reçues</h2>
		{#if d.aides}
			<p>{d.aides.lecture}</p>
			{#if d.aides.projets.length}
				<table class="fiche-a4__table rdv__projets">
					<caption class="sr-only">Derniers projets subventionnés</caption>
					<colgroup><col class="rdv__col-annee" /><col /><col class="rdv__col-dispositif" /><col class="rdv__col-montant" /></colgroup>
					<thead><tr><th scope="col">Année</th><th scope="col">Projet</th><th scope="col">Dispositif</th><th scope="col" class="n">Subvention</th></tr></thead>
					<tbody>
						{#each d.aides.projets as p, i (i)}<tr><td class="num">{p.annee}</td><td>{p.intitule}</td><td>{p.dispositif}</td><td class="n num">{p.subvention_texte} €</td></tr>{/each}
					</tbody>
				</table>
				<p class="fiche-a4__note">Les quatre projets les plus récents ; subventions versées aux communes seulement.</p>
			{/if}
		{:else}
			<p>Aucun projet subventionné n'est rattaché à ce territoire dans le fichier de la DGCL.</p>
		{/if}
	</section>

	<section aria-labelledby="note-notes">
		<h2 id="note-notes">Notes</h2>
		<div class="rdv__notes" aria-hidden="true"><span></span><span></span><span></span><span></span></div>
	</section>

	<footer class="fiche-a4__pied">
		<p>Pas encore sur cette note : les obligations et échéances (registre en cours de validation) et l'état du document d'urbanisme (source non intégrée).</p>
		<p><b>Sources :</b> {d.producteurs.join(' ; ')}.</p>
	</footer>
</article>
