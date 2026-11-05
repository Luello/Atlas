<script>
	import { lienTerritoire } from '#lib/liens.js';
	let { data } = $props();
	const total = $derived(data.groupes.reduce((n, g) => n + g.communes.length, 0));
</script>

<svelte:head>
	<title>Toutes les communes de {data.meta.departement.nom} · Territoires (prototype)</title>
</svelte:head>

<section class="section">
	<h1 class="serif">Les {total} communes de {data.meta.departement.nom}</h1>
	<nav aria-label="Initiales">
		<ul class="lettres">
			{#each data.groupes as g (g.lettre)}<li><a href="#lettre-{g.lettre}">{g.lettre}</a></li>{/each}
		</ul>
	</nav>
	{#each data.groupes as g (g.lettre)}
		<h2 id="lettre-{g.lettre}">{g.lettre}</h2>
		<ul class="communes">
			{#each g.communes as c (c.s)}
				<li><a href={lienTerritoire('commune', c.s)}>{c.n}</a> <span class="legende num">{c.cp}</span></li>
			{/each}
		</ul>
	{/each}
</section>

<style>
	h1 {
		font-size: 36px;
		line-height: 42px;
		margin: 0 0 16px;
	}
	.lettres {
		display: flex;
		flex-wrap: wrap;
		gap: 4px;
		padding: 0;
		margin: 0 0 24px;
		list-style: none;
	}
	.lettres a {
		display: inline-flex;
		align-items: center;
		justify-content: center;
		min-width: 36px;
		min-height: 36px;
		border: 1px solid var(--filet);
		border-radius: var(--rayon-s);
		background: var(--surface);
		font-weight: 600;
		text-decoration: none;
	}
	h2 {
		margin-top: 24px !important;
	}
	.communes {
		columns: 4 220px;
		column-gap: 24px;
		padding: 0;
		margin: 0;
		list-style: none;
	}
	.communes li {
		break-inside: avoid;
		padding: 3px 0;
	}
</style>
