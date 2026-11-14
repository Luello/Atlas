<script>
	import { lienApercu, lienCarte, lienComparaison, lienCentreTheme, lienFiche, lienSources, lienTerritoire, lienTheme } from '../liens.js';
	import PointsSignales from './PointsSignales.svelte';

	let { t, d } = $props();
	const ETATS_COURTS = {
		secret: 'Secret statistique',
		non_diffuse_maille: 'Non diffusé',
		hors_couverture: 'Hors champ',
		pas_encore_disponible: 'Pas encore disponible',
		sans_objet: 'Sans objet'
	};
	const lienInd = (id) => `${lienTheme(t.type, t.slug, d.themeDe[id])}#${id}`;
	const disponibles = $derived(d.themes.filter((x) => x.disponible));
	// Tuiles des thèmes rangées par familles, dans l'ordre des dimensions d'analyse.
	const familles = $derived.by(() => {
		const m = new Map();
		for (const x of disponibles) {
			const f = x.famille ?? 'Autres thèmes';
			if (!m.has(f)) m.set(f, []);
			m.get(f).push(x);
		}
		return [...m].map(([nom, themes]) => ({ nom, themes }));
	});
	const aVenir = $derived(d.themes.filter((x) => !x.disponible));
	const a = (n) => (n > 1 ? `${n} points d'attention` : "1 point d'attention");
	const f = (n) => (n > 1 ? `${n} points forts` : '1 point fort');
	const vides = $derived(d.non_dit.filter((n) => n.etat !== 'Pas encore disponible'));
</script>

<section class="bloc" aria-labelledby="titre-bref">
	<h2 id="titre-bref" class="sr-only">En bref</h2>
	<div class="bref">
		<div>
			<p class="resume serif">{d.resume.join(' ')}</p>
			<p class="legende">Texte composé par des modèles de phrases à partir des indicateurs de cette fiche.</p>
		</div>
		{#if t.situation}
			<a class="situation" href="{lienCarte('densite-de-population')}?commune={t.code}" aria-label="{t.nom} sur la carte du département">
				<span class="situation__carte" style:aspect-ratio="{d.dimensions.largeur} / {d.dimensions.hauteur}">
					<img src={lienApercu('situation')} alt="" width={d.dimensions.largeur} height={d.dimensions.hauteur} />
					<i style:left="{t.situation.x}%" style:top="{t.situation.y}%"></i>
				</span>
				<span class="legende">{t.nom} dans le département</span>
				<span class="source-ligne">Contours : IGN, data.gouv.fr (ODbL)</span>
			</a>
		{/if}
	</div>
</section>

{#if d.quiVitIci.length}
	<section class="bloc" aria-labelledby="titre-qui">
		<h2 id="titre-qui">Qui vit ici</h2>
		<ul class="qui-vit-ici">
			{#each d.quiVitIci as phrase, i (i)}<li>{phrase}</li>{/each}
		</ul>
		<p class="legende">
			Phrases composées par des modèles à partir des détails des thèmes Démographie, Logement et Contexte
			territorial (recensement de l'INSEE, aires d'attraction des villes).
		</p>
	</section>
{/if}

{#if d.enjeux.length}
	<section class="bloc" aria-labelledby="titre-enjeux">
		<h2 id="titre-enjeux">Enjeux croisés</h2>
		<div class="enjeux">
			{#each d.enjeux as e (e.id)}
				<article class="enjeu">
					<h3>{e.titre}</h3>
					<p class="legende">{e.question}</p>
					<ul>
						{#each e.lignes as l (l.id)}
							<li><a href={lienInd(l.id)}>{l.texte}</a></li>
						{/each}
					</ul>
					<p class="enjeu__bilan">{e.bilan}</p>
				</article>
			{/each}
		</div>
		<p class="legende">
			Chaque enjeu lit ensemble des indicateurs de thèmes différents, situés parmi les communes semblables ; aucune note
			ni classement. Choix des indicateurs et modèles de phrases provisoires, à valider.
		</p>
	</section>
{/if}

<section class="bloc" aria-labelledby="titre-portrait">
	<h2 id="titre-portrait">L'essentiel</h2>
	<ul class="en-bref">
		{#each d.cartes as b (b.id)}
			<li>
				{#snippet contenu()}
					<span class="legende">{b.libelle}</span>
					{#if b.etat === 'valeur' || b.etat === 'zero'}
						<span class="chiffre num">{b.valeur_texte} <small>{b.unite}</small></span>
						{#if b.evolution_texte}<span class="legende num">Évolution : {b.evolution_texte}</span>{/if}
					{:else}
						<span class="etat">{ETATS_COURTS[b.etat] ?? b.etat}</span>
					{/if}
				{/snippet}
				{#if b.ancre}<a href={lienInd(b.id)}>{@render contenu()}</a>{:else}<div class="sans-lien">{@render contenu()}</div>{/if}
			</li>
		{/each}
	</ul>
</section>

{#if d.points}
	<section class="bloc" aria-labelledby="titre-points">
		<h2 id="titre-points">Ce qui distingue {t.nom}</h2>
		<PointsSignales points={d.points} groupe={t.groupe} lien={lienInd} />
	</section>
{/if}

<section class="bloc" aria-labelledby="titre-themes">
	<h2 id="titre-themes">Approfondir par thème</h2>
	{#each familles as fam (fam.nom)}
	<h3 class="famille-titre">{fam.nom}</h3>
	<ul class="tuiles">
		{#each fam.themes as x (x.slug)}
			<li>
				<a class="tuile" href={lienTheme(t.type, t.slug, x.slug)}>
					<span class="tuile__titre">{x.theme}</span>
					<span class="tuile__question">{x.question}</span>
					<span class="tuile__chiffres">
						{#each x.cartes as c (c.id)}
							<span>
								<b class="num">{c.valeur_texte ?? ETATS_COURTS[c.etat]}</b>
								{#if c.valeur_texte}<small>{c.unite}</small>{/if}
								<small class="tuile__libelle">{c.libelle}</small>
							</span>
						{:else}
							<span><small class="tuile__libelle">Détail des données, sans chiffre clé</small></span>
						{/each}
					</span>
					{#if x.attention || x.forts}
						<span class="tuile__signaux">
							{#if x.attention}<span class="at-etat at-etat--verifier">{a(x.attention)}</span>{/if}
							{#if x.forts}<span class="at-etat at-etat--oui">{f(x.forts)}</span>{/if}
						</span>
					{/if}
				</a>
			</li>
		{/each}
	</ul>
	{/each}
	<div class="avenir">
		<p><b>{aVenir.length} thèmes à venir.</b> Leurs sources ne sont pas encore intégrées : aucun chiffre n'est affiché.</p>
		<ul>
			{#each aVenir as x (x.slug)}<li><a class="at-puce" href={lienCentreTheme(x.slug)}>{x.theme}</a></li>{/each}
		</ul>
	</div>
</section>

{#if d.communes}
	<section class="bloc" aria-labelledby="titre-communes">
		<h2 id="titre-communes">Communes membres</h2>
		<p class="legende">Par ordre alphabétique : aucune liste publique n'est classée par valeur.</p>
		<ul class="membres">
			{#each d.communes as m (m.code)}
				<li>
					{#if m.slug}<a href={lienTerritoire('commune', m.slug)}>{m.nom}</a>{:else}{m.nom}{/if}
					<span class="legende num">{m.population_texte} hab.</span>
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#if d.intercommunalites?.length}
	<section class="bloc" aria-labelledby="titre-epci">
		<h2 id="titre-epci">Intercommunalités</h2>
		<p class="legende">Par ordre alphabétique : aucune liste publique n'est classée par valeur.</p>
		<ul class="membres">
			{#each d.intercommunalites as m (m.code)}
				<li>
					<a href={lienTerritoire('epci', m.slug)}>{m.nom}</a>
					<span class="legende num">{m.nb_communes} communes · {m.population_texte} hab.</span>
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#if d.voisines.length}
	<section class="bloc" aria-labelledby="titre-voisines">
		<h2 id="titre-voisines">Communes voisines</h2>
		<p class="legende">Communes qui partagent une frontière avec {t.nom}, par ordre alphabétique.</p>
		<ul class="membres">
			{#each d.voisines as v (v.code)}
				<li>
					{#if v.slug}<a href={lienTerritoire('commune', v.slug)}>{v.nom}</a>{:else}{v.nom}{/if}
					{#if v.departement}<span class="legende">{v.departement}</span>{/if}
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#if d.outils.length}
	<section class="bloc" aria-labelledby="titre-outils">
		<h2 id="titre-outils">Aller plus loin</h2>
		<p class="legende">
			Outils publics spécialisés, présentés sans ordre de préférence. Ils s'ouvrent sur le site de leur producteur.
		</p>
		<ul class="outils">
			{#each d.outils as o (o.id)}
				<li>
					<a href={o.url} rel="external noopener">{o.nom}</a>
					<span class="legende">{o.organisme}</span>
					<span class="outils__usage">{o.usage}</span>
					{#if !o.prerempli}<span class="legende">Choisir {t.nom} dans l'outil.</span>{/if}
				</li>
			{/each}
		</ul>
	</section>
{/if}

{#if vides.length}
	<section class="bloc" aria-labelledby="titre-non-dit">
		<div class="non-dit">
			<h2 id="titre-non-dit">Ce que la fiche ne dit pas</h2>
			<ul>
				{#each vides as n (n.id)}<li><b>{n.libelle}</b> : {n.raison}</li>{/each}
			</ul>
		</div>
	</section>
{/if}

<p class="suite">
	{#if t.type === 'commune'}<a href={lienComparaison(t.slug)}>Voir toute la comparaison</a>{/if}
	<a href={lienSources(t.type, t.slug)}>Sources, texte pour un dossier et export</a>
	<a href={lienFiche(t.type, t.slug)}>Fiche d'une page à imprimer</a>
</p>
