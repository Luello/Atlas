<script>
	import { lienCentreTheme, lienIndicateur } from '#lib/liens.js';
	import { normaliser } from '#lib/texte.js';

	let { data } = $props();
	let texte = $state('');
	let etat = $state('tous');
	let usage = $state('');
	const q = $derived(normaliser(texte));
	const USAGES = [
		{ code: '', nom: 'Tous les usages' },
		{ code: 'SUB', nom: 'Dossier de subvention' },
		{ code: 'ABS', nom: 'Analyse des besoins sociaux' }
	];
	const garde = (e) =>
		(etat === 'tous' || (etat === 'calcules' ? e.calcule || e.visible_dans : !e.calcule && !e.visible_dans)) &&
		(!usage || e.usages.includes(usage)) &&
		(!q || normaliser(`${e.libelle} ${e.definition ?? ''}`).includes(q));
	const groupes = $derived(
		data.themes
			.map((t) => ({ ...t, entrees: data.catalogue.filter((e) => e.theme === t.theme && garde(e)) }))
			.filter((t) => t.entrees.length)
	);
	const total = $derived(groupes.reduce((n, g) => n + g.entrees.length, 0));
	const nbCalcules = $derived(data.catalogue.filter((e) => e.calcule).length);
</script>

<svelte:head>
	<title>Catalogue des indicateurs · Territoires (prototype)</title>
	<meta name="description" content="Tous les indicateurs par thème : définition, calcul, sources et valeurs par commune." />
</svelte:head>

<section class="section">
	<h1 class="serif titre-page">Les indicateurs</h1>
	<p class="chapo">{data.catalogue.length} indicateurs en {data.themes.length} thèmes : {nbCalcules} sont calculés dans ce prototype, les autres sont définis et attendent leur source.</p>
	<div class="filtres" role="group" aria-label="Filtrer le catalogue">
		<label class="filtre">
			<span class="sr-only">Chercher un indicateur</span>
			<input type="search" placeholder="Chercher : vacance, pauvreté, dette…" bind:value={texte} />
		</label>
		<div class="at-vues" role="group" aria-label="Disponibilité">
			{#each [['tous', 'Tous'], ['calcules', 'Disponibles'], ['attendus', 'À venir']] as [v, n] (v)}
				<button type="button" aria-pressed={etat === v} onclick={() => (etat = v)}>{n}</button>
			{/each}
		</div>
		<label class="filtre">
			<span class="sr-only">Usage</span>
			<select bind:value={usage}>
				{#each USAGES as u (u.code)}<option value={u.code}>{u.nom}</option>{/each}
			</select>
		</label>
	</div>
	<p class="legende" role="status">{total} indicateur{total > 1 ? 's' : ''}</p>
</section>

{#each groupes as g (g.slug)}
	<section class="section catalogue" aria-labelledby="c-{g.slug}">
		<h2 id="c-{g.slug}"><a href={lienCentreTheme(g.slug)}>{g.theme}</a></h2>
		<ul>
			{#each g.entrees as e (e.id)}
				<li>
					<a href={lienIndicateur(e.slug)}>{e.libelle}</a>
					{#if e.definition}<span class="legende">{e.definition}</span>{/if}
					{#if e.calcule}<span class="at-etat at-etat--oui">Disponible</span>
					{:else if e.visible_dans}<span class="at-etat at-etat--oui">Dans la page thème</span>
					{:else}<span class="at-etat at-etat--non">À venir</span>{/if}
				</li>
			{/each}
		</ul>
	</section>
{:else}
	<section class="section"><p>Aucun indicateur ne correspond à ces filtres.</p></section>
{/each}
