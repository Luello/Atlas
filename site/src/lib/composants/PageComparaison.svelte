<script>
	import { resolve } from '$app/paths';
	import { lienTheme } from '../liens.js';
	import Methode from './Methode.svelte';
	const METHODE_GROUPE = [
		'Groupe : communes de la même région, de même niveau dans la grille communale de densité et de même tranche de population.',
		'Moins de 30 communes avec une valeur diffusée dans la région : le groupe est élargi à toute la France.',
		'Le rectangle couvre la moitié centrale du groupe (du premier au troisième quart), le trait marque la médiane.',
		'« Plus élevée » ou « plus faible » : au-dessus ou au-dessous de cette moitié centrale ; aucun jugement.'
	];

	let { t, d } = $props();
	const POSITIONS = { proche: 'Proche', 'plus élevée': 'Plus élevée', 'plus faible': 'Plus faible' };
	const pct = (b) => {
		const c = b.comparaison;
		const e = Math.max(Math.abs(b.valeur - c.mediane), c.q3 - c.q1, Math.abs(c.mediane) * 0.05, 1e-9) * 1.3;
		const min = c.mediane - e;
		return (v) => Math.min(100, Math.max(0, ((v - min) / (2 * e)) * 100));
	};
</script>

<svelte:head>
	<title>Comparaison · {t.nom} · Territoires (prototype)</title>
</svelte:head>

<header class="page-tete">
	<div>
		<h1 class="serif">Comparaison avec les communes semblables</h1>
		<p class="chapo">{t.groupe ?? 'Groupe non disponible'}.</p>
	</div>
</header>

<section class="bloc" aria-labelledby="titre-c">
	<h2 id="titre-c">Position sur chaque indicateur</h2>
	<div class="defile">
		<table class="at-tableau comparaison">
			<caption class="sr-only">Position de {t.nom} par rapport à la moitié centrale des communes semblables, par thème</caption>
			<thead>
				<tr><th scope="col">Indicateur</th><th scope="col" class="n">Valeur</th><th scope="col"><span class="vue__tete">Dans le groupe <Methode id="groupe" titre="Position dans le groupe" lignes={METHODE_GROUPE} /></span></th><th scope="col">Position</th></tr>
			</thead>
			<tbody>
				{#each d.blocs as b (b.id)}
					{@const p = pct(b)}
					<tr>
						<th scope="row">
							<a href="{lienTheme(t.type, t.slug, b.theme_slug)}#{b.id}">{b.libelle}</a>
							<span class="source-ligne" title={b.source_nom}>Source : {b.source}{b.periode ? ` · ${b.periode.replace('-', ' à ')}` : ''}</span>
						</th>
						<td class="n num">{b.valeur_texte} <small>{b.unite}</small></td>
						<td class="mini-repere">
							<div class="at-repere" aria-hidden="true">
								<div class="at-repere__axe"></div>
								<div class="at-repere__milieu" style:left="{p(b.comparaison.q1)}%" style:width="{p(b.comparaison.q3) - p(b.comparaison.q1)}%"></div>
								<div class="at-repere__mediane" style:left="{p(b.comparaison.mediane)}%"></div>
								<div class="at-repere__point" style:left="{p(b.valeur)}%"></div>
							</div>
							<span class="sr-only">{b.comparaison.texte_equivalent}</span>
						</td>
						<td><span class="at-pos">{POSITIONS[b.comparaison.position] ?? b.comparaison.position}</span></td>
					</tr>
				{/each}
			</tbody>
		</table>
	</div>
	{#if d.masques.length}
		<p class="legende">Pas de repère pour : {d.masques.join(', ')} (moins de 30 communes semblables ont une valeur diffusée).</p>
	{/if}
</section>

<section class="bloc" aria-labelledby="titre-m">
	<h2 id="titre-m">Comment la commune est comparée</h2>
	<div class="texte">
		<p>
			{t.nom} est comparée aux communes de la même région qui ont le même niveau dans la grille communale de densité
			de l'INSEE et une population du même ordre. Si ce groupe compte moins de 30 communes, la comparaison se fait
			avec les communes semblables de toute la France.
		</p>
		<p>
			Le repère montre la moitié centrale du groupe (du premier au troisième quart) et sa médiane. « Plus élevée » et
			« plus faible » signifient au-dessus ou au-dessous de cette moitié centrale. Ils ne disent pas si c'est bien ou
			mal : cela dépend du contexte local.
		</p>
		{#if t.groupe_lien}
			<p><a href={resolve('/groupes/[slug]', { slug: t.groupe_lien })}>Voir les {t.groupe_taille} communes du groupe</a></p>
		{/if}
	</div>
</section>
