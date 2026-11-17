<script>
	// Comparaison libre (F-CMP-04) : jusqu'à cinq territoires de tous niveaux, tous leurs indicateurs côte à côte.
	// Colonnes par ordre alphabétique, lignes dans l'ordre des thèmes : aucun tri par valeur, aucun rang (RG20).
	// La sélection tient dans l'adresse ; rien n'est mémorisé chez le visiteur (RG31).
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import '#lib/styles/comparer.css';
	import { lienTerritoire } from '#lib/liens.js';
	import { dateLongue, normaliser, telechargerCsv } from '#lib/texte.js';

	let { data } = $props();
	const MAX = 5;
	const NIVEAUX = { commune: 'Commune', epci: 'Intercommunalité', departement: 'Département' };
	const ETATS = {
		secret: 'secret statistique',
		non_diffuse_maille: 'non diffusé',
		hors_couverture: 'hors champ',
		pas_encore_disponible: 'pas encore disponible',
		sans_objet: 'sans objet'
	};
	let choisis = $state([]); // territoires de l'index
	let fiches = $state({}); // clé → indicateurs chargés
	let saisie = $state('');
	let pret = $state(false);

	const cle = (t) => `${t.t}-${t.s}`;
	const parCode = $derived(new Map(data.territoires.map((t) => [t.c, t])));
	const tries = $derived([...choisis].sort((a, b) => a.n.localeCompare(b.n, 'fr')));
	const propositions = $derived.by(() => {
		const q = normaliser(saisie);
		if (q.length < 2) return [];
		return data.territoires.filter((t) => !choisis.includes(t) && (normaliser(t.n).includes(q) || t.c.startsWith(q))).slice(0, 8);
	});
	// Lignes : les indicateurs du premier territoire chargé, dans l'ordre des thèmes du service.
	const lignes = $derived.by(() => {
		const vus = new Map();
		for (const t of tries) for (const i of fiches[cle(t)]?.indicateurs ?? []) if (!vus.has(i.id)) vus.set(i.id, i);
		const rang = (th) => data.themes.indexOf(th);
		return [...vus.values()].sort((a, b) => rang(a.theme) - rang(b.theme));
	});
	const themes = $derived([...new Set(lignes.map((l) => l.theme))]);

	function valeur(t, id) {
		const i = fiches[cle(t)]?.indicateurs.find((x) => x.id === id);
		if (!fiches[cle(t)]) return '…';
		if (!i) return '—';
		if (i.etat === 'valeur' || i.etat === 'zero') return `${i.valeur_texte}${i.unite ? ` ${i.unite}` : ''}`;
		return ETATS[i.etat] ?? i.etat;
	}
	const periode = (id) => {
		const p = new Set(tries.map((t) => fiches[cle(t)]?.indicateurs.find((x) => x.id === id)?.periode).filter(Boolean));
		return p.size === 1 ? [...p][0] : p.size ? 'plusieurs années' : '';
	};

	async function charger(t) {
		if (fiches[cle(t)]) return;
		const r = await fetch(resolve('/donnees/territoires/[cle].json', { cle: cle(t) }));
		if (!r.ok) return;
		// La réponse est lue avant de recopier `fiches` : sinon la dernière arrivée effacerait les autres.
		const f = await r.json();
		fiches = { ...fiches, [cle(t)]: f };
	}
	function ecrireAdresse() {
		const u = new URL(location.href);
		if (choisis.length) u.searchParams.set('t', choisis.map((t) => t.c).join(','));
		else u.searchParams.delete('t');
		history.replaceState(history.state, '', u);
	}
	function ajouter(t) {
		if (choisis.length >= MAX || choisis.includes(t)) return;
		choisis = [...choisis, t];
		saisie = '';
		charger(t);
		ecrireAdresse();
	}
	function retirer(t) {
		choisis = choisis.filter((x) => x !== t);
		ecrireAdresse();
	}
	onMount(() => {
		const codes = (new URLSearchParams(location.search).get('t') ?? '').split(',').filter(Boolean);
		for (const c of codes.slice(0, MAX)) if (parCode.get(c)) ajouter(parCode.get(c));
		pret = true;
	});
	function exporter() {
		telechargerCsv(
			'comparaison.csv',
			['Thème', 'Indicateur', 'Année', ...tries.map((t) => t.n)],
			lignes.map((l) => [l.theme, l.libelle, periode(l.id), ...tries.map((t) => valeur(t, l.id))])
		);
	}
</script>

<svelte:head>
	<title>Comparer des territoires · Territoires (prototype)</title>
	<meta name="description" content="Comparer côte à côte jusqu'à cinq communes, intercommunalités ou départements, sur tous leurs indicateurs, sans classement." />
</svelte:head>

<header class="page-tete page-tete--seule">
	<div>
		<p class="surtitre">Comparer</p>
		<h1 class="serif">Comparer des territoires</h1>
		<p class="chapo">Jusqu'à {MAX} communes, intercommunalités ou départements, côte à côte sur tous leurs indicateurs. Aucun classement : les colonnes suivent l'ordre alphabétique.</p>
	</div>
</header>

<section class="bloc comparer-choix" aria-labelledby="titre-choix">
	<h2 id="titre-choix" class="sr-only">Choisir les territoires</h2>
	<div class="at-recherche">
		<label for="comparer-saisie">Ajouter un territoire ({choisis.length} sur {MAX})</label>
		<input id="comparer-saisie" type="search" autocomplete="off" placeholder="Nom ou code officiel" bind:value={saisie} disabled={choisis.length >= MAX} />
		{#if propositions.length}
			<ul class="comparer-propositions">
				{#each propositions as t (t.t + t.c)}
					<li><button type="button" onclick={() => ajouter(t)}>{t.n} <small class="legende">{NIVEAUX[t.t]} · {t.c}</small></button></li>
				{/each}
			</ul>
		{/if}
	</div>
	{#if choisis.length}
		<ul class="comparer-puces">
			{#each tries as t (t.t + t.c)}
				<li class="at-puce">{t.n} <button type="button" aria-label="Retirer {t.n}" onclick={() => retirer(t)}>×</button></li>
			{/each}
		</ul>
	{:else if pret}
		<p class="legende">Ajoutez au moins deux territoires. Depuis « Lire le territoire », les territoires épinglés s'ouvrent ici directement.</p>
	{/if}
</section>

{#if tries.length}
	<section class="bloc" aria-labelledby="titre-tableau">
		<div class="vue__tete">
			<h2 id="titre-tableau">Tous les indicateurs</h2>
			<button type="button" class="at-btn at-btn--secondaire" onclick={exporter} disabled={!lignes.length}>Télécharger (CSV)</button>
		</div>
		<div class="defile">
			<table class="at-tableau comparer-tableau">
				<caption class="sr-only">Indicateurs des territoires choisis, par thème</caption>
				<thead>
					<tr>
						<th scope="col">Indicateur</th>
						{#each tries as t (t.t + t.c)}<th scope="col" class="n"><a href={lienTerritoire(t.t, t.s)}>{t.n}</a><br /><small class="legende">{NIVEAUX[t.t]}</small></th>{/each}
					</tr>
				</thead>
				{#each themes as th (th)}
					<tbody>
						<tr class="comparer-theme"><th scope="rowgroup" colspan={tries.length + 1}>{th}</th></tr>
						{#each lignes.filter((l) => l.theme === th) as l (l.id)}
							<tr>
								<th scope="row">{l.libelle}{#if periode(l.id)}{' '}<small class="legende num">({periode(l.id)})</small>{/if}</th>
								{#each tries as t (t.t + t.c)}<td class="n num">{valeur(t, l.id)}</td>{/each}
							</tr>
						{/each}
					</tbody>
				{/each}
			</table>
		</div>
		<p class="legende">
			Valeurs des fiches publiées{data.miseAJour ? `, données du ${dateLongue(data.miseAJour)}` : ''}. Une intercommunalité et le département
			ont leurs valeurs recalculées depuis leurs communes ; un indicateur qui ne s'additionne pas n'y est pas diffusé.
		</p>
	</section>
{/if}
