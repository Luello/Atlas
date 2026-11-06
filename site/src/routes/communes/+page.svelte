<script>
	import { lienTerritoire } from '#lib/liens.js';
	let { data } = $props();
	const total = $derived(data.groupes.reduce((n, g) => n + g.communes.length, 0));
</script>

<svelte:head>
	<title>Territoires de {data.meta.departement.nom} · Territoires (prototype)</title>
</svelte:head>

<section class="section">
	<h1 class="serif">Les territoires de {data.meta.departement.nom}</h1>
	<p class="legende">{total} communes et {data.epci.length} intercommunalités, par ordre alphabétique.</p>
	<h2 class="intertitre">Intercommunalités</h2>
	<ul class="communes">
		{#each data.epci as e (e.s)}<li><a href={lienTerritoire('epci', e.s)}>{e.n}</a></li>{/each}
	</ul>
	<h2 class="intertitre">Communes</h2>
	<nav aria-label="Initiales">
		<ul class="lettres">
			{#each data.groupes as g (g.lettre)}<li><a href="#lettre-{g.lettre}">{g.lettre}</a></li>{/each}
		</ul>
	</nav>
	{#each data.groupes as g (g.lettre)}
		<h3 class="lettre" id="lettre-{g.lettre}">{g.lettre}</h3>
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
	.intertitre {
		margin-top: 28px !important;
	}
	.lettre {
		font: 600 20px/26px var(--font-serif);
		margin: 24px 0 8px;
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
