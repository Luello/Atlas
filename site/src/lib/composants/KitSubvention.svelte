<script>
	// Kit « dossier de subvention » (F-DOC-03) : choisir les indicateurs de contexte, puis copier un paragraphe et un
	// tableau sourcés (RG37). Le paragraphe assemble des phrases composées par modèles (RG30) ; rien n'est rédigé ici.
	// Le tableau se copie avec des tabulations : il se colle en tableau dans un traitement de texte ou un tableur.
	import { lienProduire } from '../liens.js';
	import { dateLongue, telechargerCsv } from '../texte.js';

	let { t, d } = $props();
	const miseAJour = $derived(t.cartouche.mise_a_jour);
	let choisis = $state(new Set());
	let etat = $state('');
	$effect.pre(() => {
		if (!choisis.size) choisis = new Set(d.indicateurs.filter((i) => i.portrait).map((i) => i.id));
	});
	const themes = $derived([...new Set(d.indicateurs.map((i) => i.theme))]);
	const retenus = $derived(d.indicateurs.filter((i) => choisis.has(i.id)));
	const sources = $derived([...new Set([...retenus.map((i) => i.source), d.aides ? d.sourceAides : null].filter(Boolean))].sort((a, b) => a.localeCompare(b, 'fr')));
	const date = $derived(miseAJour ? ` Données du ${dateLongue(miseAJour)}, Territoires (prototype).` : '');
	const paragraphe = $derived(
		[d.resume.join(' '), ...retenus.filter((i) => i.phrase && !d.resume.includes(i.phrase)).map((i) => i.phrase), d.aides?.lecture ? `Aides d'investissement de l'État : ${d.aides.lecture.charAt(0).toLowerCase()}${d.aides.lecture.slice(1)}` : '']
			.filter(Boolean)
			.join(' ') + `\n\nSources : ${sources.join(' ; ')}.${date}`
	);
	const entetes = $derived(['Indicateur', t.nom, ...(t.type === 'departement' ? [] : [d.departement]), 'France', 'Année', 'Source']);
	const lignes = $derived(
		retenus.map((i) => [
			i.libelle,
			`${i.valeur_texte}${i.unite ? ` ${i.unite}` : ''}`,
			...(t.type === 'departement' ? [] : [i.departement ?? '—']),
			i.france ?? '—',
			i.periode ?? '',
			i.source ?? ''
		])
	);
	const tableau = $derived([entetes, ...lignes].map((l) => l.join('\t')).join('\n') + `\n\nSources : ${sources.join(' ; ')}.${date}`);

	function basculer(id) {
		const s = new Set(choisis);
		s.has(id) ? s.delete(id) : s.add(id);
		choisis = s;
	}
	async function copier(texte, quoi) {
		try {
			await navigator.clipboard.writeText(texte);
			etat = `${quoi} copié, avec ses sources.`;
		} catch {
			etat = 'Copie refusée par le navigateur : sélectionnez le texte.';
		}
	}
</script>

<header class="page-tete">
	<div>
		<p class="surtitre"><a href={lienProduire(t.type, t.slug)}>Produire</a></p>
		<h1 class="serif">Dossier de subvention</h1>
		<p class="chapo">Un paragraphe de contexte et un tableau prêts à coller dans un dossier (DETR, DSIL, fonds régionaux ou européens). Choisissez les indicateurs ; chaque chiffre garde sa source et son année.</p>
	</div>
</header>

<section class="bloc" aria-labelledby="kit-choix">
	<h2 id="kit-choix">Indicateurs de contexte</h2>
	<p class="legende">{retenus.length} retenus. Par défaut, ceux du portrait ; seuls les indicateurs qui ont une valeur publiée sont proposés.</p>
	<div class="kit-choix">
		{#each themes as th (th)}
			<fieldset>
				<legend>{th}</legend>
				{#each d.indicateurs.filter((i) => i.theme === th) as i (i.id)}
					<label><input type="checkbox" checked={choisis.has(i.id)} onchange={() => basculer(i.id)} /> {i.libelle}</label>
				{/each}
			</fieldset>
		{/each}
	</div>
</section>

<section class="bloc" aria-labelledby="kit-paragraphe">
	<h2 id="kit-paragraphe">Paragraphe de contexte</h2>
	<textarea class="texte-dossier" readonly rows="9" aria-labelledby="kit-paragraphe">{paragraphe}</textarea>
	<div class="actions">
		<button class="at-btn at-btn--principal" type="button" onclick={() => copier(paragraphe, 'Paragraphe')}>Copier le paragraphe</button>
	</div>
</section>

<section class="bloc" aria-labelledby="kit-tableau">
	<h2 id="kit-tableau">Tableau d'indicateurs</h2>
	<div class="defile">
		<table class="at-tableau">
			<caption class="sr-only">Indicateurs retenus pour le dossier</caption>
			<thead><tr>{#each entetes as e (e)}<th scope="col">{e}</th>{/each}</tr></thead>
			<tbody>{#each lignes as l, k (k)}<tr>{#each l as c, j (j)}{#if j === 0}<th scope="row">{c}</th>{:else}<td class:num={j < l.length - 1}>{c}</td>{/if}{/each}</tr>{/each}</tbody>
		</table>
	</div>
	<div class="actions">
		<button class="at-btn at-btn--principal" type="button" onclick={() => copier(tableau, 'Tableau')}>Copier le tableau</button>
		<button class="at-btn at-btn--secondaire" type="button" onclick={() => telechargerCsv(`${t.slug}-dossier.csv`, entetes, lignes)}>Télécharger (CSV)</button>
		<span class="legende" role="status">{etat}</span>
	</div>
</section>

<section class="bloc" aria-labelledby="kit-aides">
	<h2 id="kit-aides">Aides de l'État déjà reçues</h2>
	{#if d.aides}
		<p>{d.aides.lecture}</p>
		{#if d.aides.projets.length}
			<div class="defile">
				<table class="at-tableau">
					<caption class="sr-only">Projets subventionnés, du plus récent au plus ancien</caption>
					<thead><tr><th scope="col">Année</th><th scope="col">Projet</th><th scope="col">Dispositif</th><th scope="col" class="n">Subvention</th><th scope="col" class="n">Coût HT</th></tr></thead>
					<tbody>
						{#each d.aides.projets as p, i (i)}
							<tr><td class="num">{p.annee}</td><td>{p.intitule}</td><td>{p.dispositif}</td><td class="n num">{p.subvention_texte} €</td><td class="n num">{p.cout_texte ? `${p.cout_texte} €` : '—'}</td></tr>
						{/each}
					</tbody>
				</table>
			</div>
		{/if}
		<p class="legende">Source : {d.sourceAides}. Subventions versées aux communes ; celles versées à une intercommunalité n'y figurent pas.</p>
	{:else}
		<p>Aucun projet subventionné n'est rattaché à ce territoire dans le fichier de la DGCL.</p>
	{/if}
</section>
