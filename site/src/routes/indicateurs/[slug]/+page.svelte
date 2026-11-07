<script>
	import { resolve } from '$app/paths';
	import { lienApercu, lienCarte, lienCentreTheme, lienTerritoire, lienTheme } from '#lib/liens.js';
	import { normaliser, telechargerCsv } from '#lib/texte.js';

	let { data } = $props();
	const f = $derived(data.f);
	const PAS = 20;
	let filtre = $state('');
	let epci = $state('');
	// Le tableau s'affiche par tranches : créer 698 lignes d'un coup dépassait 200 ms sur mobile (INP).
	const TRANCHE = 100;
	let limite = $state(PAS);
	const q = $derived(normaliser(filtre));
	const epcis = $derived([...new Set(f.valeurs.map((v) => v.e).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'fr')));
	// Tri et noms normalisés une seule fois : le filtre ne retravaille pas 698 communes à chaque lettre.
	const triees = $derived(
		[...f.valeurs]
			.sort((a, b) => a.n.localeCompare(b.n, 'fr'))
			.map((v) => ({ ...v, cle: normaliser(v.n), href: lien(v) }))
	);
	const lignes = $derived(triees.filter((v) => (!q || v.cle.includes(q)) && (!epci || v.e === epci)));
	const montrees = $derived(lignes.slice(0, limite));
	const restantes = $derived(lignes.length - montrees.length);
	const maxH = $derived(Math.max(...f.histogramme.map((h) => h.n), 1));
	function exporter() {
		telechargerCsv(
			`${f.slug}.csv`,
			['Code', 'Commune', 'Intercommunalité', f.libelle + (f.unite ? ` (${f.unite})` : ''), 'Période', 'État', 'Fiabilité'],
			triees.map((v) => [v.c, v.n, v.e, v.t, v.p, v.m ?? 'Valeur', v.f])
		);
	}
	const lien = (v) => (f.calcule && f.theme_slug ? `${lienTheme('commune', v.s, f.theme_slug)}#${f.id}` : lienTerritoire('commune', v.s));
</script>

<svelte:head>
	<title>{f.libelle} · indicateur · Territoires (prototype)</title>
	<meta name="description" content="{f.libelle} : définition, calcul, sources et valeurs par commune." />
</svelte:head>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/indicateurs') + '/'}>Indicateurs</a></li>
		<li><a href={lienCentreTheme(f.theme_slug)}>{f.theme}</a></li>
		<li><span aria-current="page">{f.libelle}</span></li>
	</ol>
</nav>

<header class="page-tete page-tete--seule">
	<div>
		<p class="surtitre">Indicateur · {f.theme}</p>
		<h1 class="serif">{f.libelle}</h1>
		{#if f.definition}<p class="chapo">{f.definition}</p>{/if}
	</div>
</header>

{#if !f.calcule}
	<p class="at-bandeau bandeau-seul">
		{#if f.visible_dans}
			Pas de calcul propre dans ce prototype, mais le détail se lit dans la
			<a href={lienCentreTheme(f.visible_dans)}>page du thème</a>.
		{:else}
			Cet indicateur est défini, mais sa source n'est pas encore intégrée. Aucune valeur n'est affichée : rien n'est estimé.
		{/if}
	</p>
	<section class="bloc" aria-labelledby="titre-fiche">
		<h2 id="titre-fiche">Ce qui est prévu</h2>
		<dl class="faits">
			{#if f.unite}<div><dt>Unité</dt><dd>{f.unite}</dd></div>{/if}
			{#if f.maille}<div><dt>Échelle la plus fine</dt><dd>{f.maille}</dd></div>{/if}
			<div><dt>Sources attendues</dt><dd class="num">{f.sources_attendues}</dd></div>
		</dl>
	</section>
{:else}
	<section class="bloc" aria-labelledby="titre-fiche">
		<h2 id="titre-fiche">Définition et calcul</h2>
		<dl class="faits">
			{#if f.unite}<div><dt>Unité</dt><dd>{f.unite}</dd></div>{/if}
			<div><dt>Calcul dans ce prototype</dt><dd>{f.calcul_texte}</dd></div>
			<div><dt>Source</dt><dd>{f.source.nom} ({f.source.producteur})</dd></div>
			<div><dt>Licence</dt><dd>{f.source.licence}</dd></div>
			{#if f.periode}<div><dt>Période</dt><dd class="num">{f.periode}</dd></div>{/if}
			<div><dt>Fiabilité de base</dt><dd>{f.fiabilite_mot}</dd></div>
			{#if f.maille}<div><dt>Échelle la plus fine prévue</dt><dd>{f.maille}</dd></div>{/if}
		</dl>
		{#if f.methode}
			<div class="methode methode--ouverte">
				<p class="methode__titre">Calcul</p>
				<ul>{#each f.methode.calcul as l, i (i)}<li>{l}</li>{/each}</ul>
				{#if f.methode.choix.length}
					<p class="methode__titre">Choix faits</p>
					<ul>
						{#each f.methode.choix as c, i (i)}<li>{#if c.statut === 'provisoire'}<span class="a-decider">À décider</span>{/if}{c.texte}</li>{/each}
					</ul>
				{/if}
				<p class="methode__titre">Règles appliquées</p>
				<ul>{#each f.methode.regles as r, i (i)}<li>{r}</li>{/each}</ul>
			</div>
		{/if}
		{#if f.ecart_definition}
			<p class="at-bandeau ecart"><b>Écart avec la définition cible.</b>&nbsp;{f.ecart_definition}</p>
		{/if}
	</section>

	{#if f.histogramme.length}
		<section class="bloc" aria-labelledby="titre-h">
			<h2 id="titre-h">Comment les communes se répartissent</h2>
			<p class="legende">Nombre de communes par tranche de valeur. La forme d'ensemble, sans noms : aucun classement n'est publié.</p>
			<div class="histogramme" aria-hidden="true">
				{#each f.histogramme as h, i (i)}
					<span class="histogramme__col" title="De {h.de} à {h.a} : {h.n} communes"><span style:height="{(h.n / maxH) * 100}%"></span></span>
				{/each}
			</div>
			<p class="histogramme__axe legende num" aria-hidden="true"><span>{f.histogramme[0].de}</span><span>{f.histogramme[f.histogramme.length - 1].a} et plus</span></p>
			<details class="vue__tableau">
				<summary>Voir les données en tableau</summary>
				<table class="at-tableau">
					<caption class="sr-only">Nombre de communes par tranche de valeur</caption>
					<thead><tr><th scope="col">Tranche</th><th scope="col" class="n">Communes</th></tr></thead>
					<tbody>
						{#each f.histogramme as h, i (i)}<tr><th scope="row" class="num">De {h.de} à {h.a}</th><td class="n num">{h.n}</td></tr>{/each}
					</tbody>
				</table>
			</details>
			{#if f.references.length}
				<dl class="reperes-ind">
					{#each f.references as r (r.nom)}<div><dt>{r.nom}</dt><dd class="num">{r.texte} {f.unite}</dd></div>{/each}
				</dl>
			{/if}
			<ul class="etats-ind">
				{#each f.etats as e (e.mot)}<li><b class="num">{e.n}</b> {e.mot.toLowerCase()}</li>{/each}
			</ul>
			<p class="vue__source" title={f.source.nom}>Source : {f.source.producteur}{#if f.periode}{' · '}<span class="num">{f.periode.replace('-', ' à ')}</span>{/if}</p>
		</section>
	{/if}

	{#if data.carte}
		<section class="bloc" aria-labelledby="titre-carte">
			<h2 id="titre-carte">Sur la carte</h2>
			<a class="apercu-carte" href={lienCarte(data.carte)}>
				<img src={lienApercu(data.carte)} alt="" loading="lazy" width={data.dimensions.largeur} height={data.dimensions.hauteur} />
				<span>Ouvrir la carte interactive</span>
			</a>
			<p class="vue__source" title={f.source.nom}>Source : {f.source.producteur}. Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL.</p>
		</section>
	{/if}

	{#if f.anomalies?.length}
		<section class="bloc" aria-labelledby="titre-anomalies">
			<h2 id="titre-anomalies">Anomalies repérées ({f.anomalies.length})</h2>
			<p class="legende">Par ordre alphabétique des communes. <a href={resolve('/sources-et-methode/controles') + '/'}>Comment elles sont détectées</a></p>
			<details class="vue__tableau" open={f.anomalies.length <= 10}>
				<summary>Voir les {f.anomalies.length} explications</summary>
				<ul class="liste-anomalies">
					{#each f.anomalies as a, i (i)}
						<li class:fort={a.niveau === 'attention'}><a href={lienTerritoire('commune', a.s)}>{a.n}</a> : {a.texte}</li>
					{/each}
				</ul>
			</details>
		</section>
	{/if}

	<section class="bloc" aria-labelledby="titre-v">
		<h2 id="titre-v">Valeur dans chaque commune</h2>
		<p class="legende">Par ordre alphabétique : le service ne publie aucun classement de communes.</p>
		<div class="filtres">
			<label class="filtre">
				<span class="sr-only">Chercher une commune</span>
				<input type="search" placeholder="Chercher une commune" bind:value={filtre} oninput={() => (limite = PAS)} />
			</label>
			<label class="filtre">
				<span class="sr-only">Intercommunalité</span>
				<select bind:value={epci} onchange={() => (limite = PAS)}>
					<option value="">Toutes les intercommunalités</option>
					{#each epcis as e (e)}<option value={e}>{e}</option>{/each}
				</select>
			</label>
			<button class="at-btn at-btn--secondaire" type="button" onclick={exporter}>Télécharger le tableau (CSV)</button>
		</div>
		<div class="defile">
			<table class="at-tableau">
				<caption class="sr-only">{f.libelle} par commune, par ordre alphabétique</caption>
				<thead><tr><th scope="col">Commune</th><th scope="col" class="n">Valeur</th><th scope="col">Fiabilité</th></tr></thead>
				<tbody>
					{#each montrees as v (v.c)}
						<tr>
							<th scope="row"><a href={v.href}>{v.n}</a></th>
							<td class="n num">{#if v.t !== null}{v.t} <small>{f.unite}</small>{:else}<span class="legende">{v.m}</span>{/if}</td>
							<td class="legende">{v.f ?? ''}</td>
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
		<p class="legende" role="status">{montrees.length} commune{montrees.length > 1 ? 's' : ''} sur {lignes.length}</p>
		{#if restantes > 0}
			<button class="at-btn at-btn--discret" type="button" onclick={() => (limite += TRANCHE)}>
				Afficher {Math.min(TRANCHE, restantes)} communes de plus
			</button>
		{/if}
	</section>
{/if}
