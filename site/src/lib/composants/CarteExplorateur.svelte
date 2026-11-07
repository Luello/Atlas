<script>
	// Explorateur de cartes (F-CAR-02, F-CAR-03) : SVG seul, sans bibliothèque. La géométrie est chargée à part ;
	// en attendant, l'aperçu statique occupe la même place. La liste alphabétique est l'équivalent au clavier.
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import Methode from './Methode.svelte';
	import { lienApercu, lienCarte, lienIndicateur, lienTerritoire, lienTheme } from '../liens.js';
	import { formaterNombre, normaliser } from '../texte.js';

	let { couche, couches, themes, dimensions } = $props();
	const RAYON = 80; // rayon du plus grand symbole, en unités de la carte

	let fond = $state(null);
	let survol = $state(null);
	let choisie = $state(null);
	let bulle = $state({ x: 0, y: 0 });
	let cadre = $state(null); // portion affichée ; null : tout le département
	let recherche = $state('');
	let listeOuverte = $state(false);
	let conteneur = $state();

	const groupes = $derived(
		themes.map((t) => ({ ...t, liste: couches.filter((c) => c.theme === t.theme) })).filter((g) => g.liste.length)
	);
	const parCode = $derived(new Map((fond?.communes ?? []).map((c) => [c.c, c])));
	const parNom = $derived(new Map((fond?.communes ?? []).map((c) => [normaliser(c.n), c])));
	const alphabetique = $derived(
		fond ? [...fond.communes].sort((a, b) => a.n.localeCompare(b.n, 'fr')) : []
	);
	const themeSlug = $derived(themes.find((t) => t.theme === couche.theme)?.slug);
	const vue = $derived(cadre ? `${cadre.x} ${cadre.y} ${cadre.l} ${cadre.h}` : `0 0 ${dimensions.largeur} ${dimensions.hauteur}`);
	const zoom = $derived(cadre ? dimensions.largeur / cadre.l : 1);
	const symboles = $derived(
		couche.mode === 'symboles' && fond
			? fond.communes
					.filter((c) => couche.valeurs[c.c]?.v)
					.map((c) => ({ ...c, r: RAYON * Math.sqrt(couche.valeurs[c.c].v / (couche.maximum || 1)) }))
					.sort((a, b) => b.r - a.r)
			: []
	);
	const REPERES = $derived(couche.mode === 'symboles' ? [couche.maximum, couche.maximum / 4].map((v) => ({ v, r: RAYON * Math.sqrt(v / (couche.maximum || 1)) })) : []);

	function remplissage(code) {
		const v = couche.valeurs[code];
		if (couche.mode === 'symboles') return 'var(--carte-fond)';
		if (v && 'k' in v) return `var(${couche.classes[v.k].teinte})`;
		return v?.m === 'Secret statistique' ? 'url(#hachure-secret)' : 'url(#hachure-absent)';
	}
	const valeurDe = (code) => {
		const v = couche.valeurs[code];
		if (!v) return 'Non disponible';
		return v.t !== undefined ? `${v.t} ${couche.unite}` : v.m;
	};

	onMount(async () => {
		const reponse = await fetch(resolve('/cartes/fond.json'));
		fond = await reponse.json();
		const code = new URLSearchParams(location.search).get('commune');
		if (code && parCode.get(code)) selectionner(parCode.get(code));
	});

	function borner(l, x, y) {
		const h = (l * dimensions.hauteur) / dimensions.largeur;
		return { l, h, x: Math.max(0, Math.min(x, dimensions.largeur - l)), y: Math.max(0, Math.min(y, dimensions.hauteur - h)) };
	}
	function zoomer(facteur, cx, cy) {
		const l0 = cadre?.l ?? dimensions.largeur;
		const l = Math.min(dimensions.largeur, Math.max(160, l0 / facteur));
		if (l >= dimensions.largeur) return void (cadre = null);
		const h0 = (l0 * dimensions.hauteur) / dimensions.largeur;
		const x = cx ?? (cadre?.x ?? 0) + l0 / 2;
		const y = cy ?? (cadre?.y ?? 0) + h0 / 2;
		cadre = borner(l, x - l / 2, y - ((l * dimensions.hauteur) / dimensions.largeur) / 2);
	}
	function selectionner(c) {
		choisie = c;
		zoomer(1, c.x, c.y);
		if (!cadre) cadre = borner(1100, c.x - 550, c.y - (550 * dimensions.hauteur) / dimensions.largeur);
		const url = new URL(location.href);
		url.searchParams.set('commune', c.c);
		history.replaceState(history.state, '', url);
	}
	function allerA(ev) {
		const c = parNom.get(normaliser(ev.currentTarget.value));
		if (c) {
			selectionner(c);
			recherche = '';
		}
	}

	// Déplacement à la souris ou au doigt, une fois la carte agrandie.
	let glisse = null;
	let deplace = false;
	function presser(ev) {
		deplace = false;
		if (cadre) glisse = { px: ev.clientX, py: ev.clientY, x: cadre.x, y: cadre.y };
	}
	function bouger(ev) {
		const code = ev.target.dataset?.c;
		survol = code && parCode.get(code) ? parCode.get(code) : null;
		const r = conteneur.getBoundingClientRect();
		bulle = { x: Math.min(ev.clientX - r.left + 12, r.width - 200), y: Math.max(ev.clientY - r.top - 12, 4) };
		if (glisse) {
			const u = cadre.l / r.width;
			const dx = (glisse.px - ev.clientX) * u;
			const dy = (glisse.py - ev.clientY) * u;
			if (Math.abs(dx) + Math.abs(dy) > 3 * u) deplace = true;
			cadre = borner(cadre.l, glisse.x + dx, glisse.y + dy);
		}
	}
	function relacher(ev) {
		glisse = null;
		if (deplace) return;
		const code = ev.target.dataset?.c;
		if (code && parCode.get(code)) {
			choisie = parCode.get(code);
			const url = new URL(location.href);
			url.searchParams.set('commune', code);
			history.replaceState(history.state, '', url);
		}
	}
	function changer(ev) {
		const suite = choisie ? `?commune=${choisie.c}` : '';
		goto(lienCarte(ev.currentTarget.value) + suite, { noScroll: true, keepFocus: true });
	}
</script>

<nav aria-label="Fil d'Ariane">
	<ol class="at-ariane ariane-page">
		<li><a href={resolve('/cartes') + '/'}>Cartes</a></li>
		<li><span aria-current="page">{couche.titre}</span></li>
	</ol>
</nav>

<header class="page-tete page-tete--seule carte-tete">
	<div>
		<h1 class="serif">{couche.titre}</h1>
		<p class="chapo">{couche.unite}{couche.periode ? ` · ${couche.periode.replace('-', ' à ')}` : ''}</p>
	</div>
	<div class="carte-outils">
		<label class="filtre">
			<span>Carte</span>
			<select value={couche.slug} onchange={changer}>
				{#each groupes as g (g.slug)}
					<optgroup label={g.theme}>
						{#each g.liste as c (c.slug)}<option value={c.slug}>{c.titre}</option>{/each}
					</optgroup>
				{/each}
			</select>
		</label>
		<label class="filtre">
			<span>Commune</span>
			<input list="communes-carte" placeholder="Aller à une commune" bind:value={recherche} onchange={allerA} />
			<datalist id="communes-carte">
				{#each alphabetique as c (c.c)}<option value={c.n}></option>{/each}
			</datalist>
		</label>
	</div>
</header>

<div class="carte-corps">
	<div class="at-carte carte-vue" bind:this={conteneur} style:aspect-ratio="{dimensions.largeur} / {dimensions.hauteur}">
		{#if fond}
			<!-- svelte-ignore a11y_no_noninteractive_element_interactions, a11y_click_events_have_key_events : la liste alphabétique et le champ Commune sont l'équivalent au clavier (F-CAR-03) -->
			<svg
				viewBox={vue}
				role="img"
				aria-label="Carte des communes : {couche.titre}. Valeurs détaillées dans la liste sous la carte."
				class:deplacable={cadre}
				onpointerdown={presser}
				onpointermove={bouger}
				onpointerup={relacher}
				onpointerleave={() => {
					survol = null;
					glisse = null;
				}}
			>
				<defs>
					<pattern id="hachure-secret" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
						<rect width="16" height="16" fill="var(--surface-sourde)" />
						<line x1="0" y1="0" x2="0" y2="16" stroke="var(--donnees-secret)" stroke-width="4" />
					</pattern>
					<pattern id="hachure-absent" width="24" height="24" patternUnits="userSpaceOnUse">
						<rect width="24" height="24" fill="var(--donnees-sans)" />
						<circle cx="12" cy="12" r="3" fill="var(--donnees-secret)" />
					</pattern>
				</defs>
				<g class="communes">
					{#each fond.communes as c (c.c)}<path d={c.d} data-c={c.c} fill={remplissage(c.c)} />{/each}
				</g>
				<path class="limite-epci" d={fond.epci} vector-effect="non-scaling-stroke" />
				<path class="limite-dep" d={fond.departement} vector-effect="non-scaling-stroke" />
				{#each symboles as s (s.c)}
					<circle class="symbole" cx={s.x} cy={s.y} r={s.r / Math.sqrt(zoom)} data-c={s.c} vector-effect="non-scaling-stroke" />
				{/each}
				{#if survol && survol !== choisie}<path class="commune-survol" d={survol.d} vector-effect="non-scaling-stroke" />{/if}
				{#if choisie}<path class="commune-choisie" d={choisie.d} vector-effect="non-scaling-stroke" />{/if}
			</svg>
			<div class="at-outils carte-zoom at-flottant">
				<button type="button" aria-label="Agrandir" onclick={() => zoomer(1.6)}>+</button>
				<button type="button" aria-label="Réduire" onclick={() => zoomer(1 / 1.6)}>−</button>
				<button type="button" aria-label="Voir tout le département" onclick={() => (cadre = null)}>⤢</button>
			</div>
			{#if survol}
				<div class="infobulle" style:left="{bulle.x}px" style:top="{bulle.y}px">
					<b>{survol.n}</b>
					<span>{valeurDe(survol.c)}</span>
				</div>
			{/if}
		{:else}
			<!-- Le contour léger occupe la place en attendant la géométrie ; sans JavaScript, l'aperçu complet le remplace. -->
			<img src={lienApercu('situation')} alt="" width={dimensions.largeur} height={dimensions.hauteur} />
			<noscript><img class="carte-sans-js" src={lienApercu(couche.slug)} alt="Carte : {couche.titre}" /></noscript>
		{/if}
	</div>

	<aside class="carte-cote" aria-label="Légende et commune choisie">
		{#if choisie}
			<div class="at-surface carte-choix" aria-live="polite">
				<p class="surtitre">Commune choisie</p>
				<h2 class="serif">{choisie.n}</h2>
				<p class="carte-valeur num">{valeurDe(choisie.c)}</p>
				<p class="carte-liens">
					<a href={lienTerritoire('commune', choisie.s)}>Ouvrir le portrait</a>
					{#if themeSlug && themes.length && couche.fiche}<a href={lienTheme('commune', choisie.s, themeSlug)}>Voir le thème</a>{/if}
				</p>
				<button class="at-btn at-btn--discret" type="button" onclick={() => { choisie = null; cadre = null; }}>Retirer la sélection</button>
			</div>
		{:else}
			<p class="legende carte-consigne">Survolez une commune pour lire sa valeur, cliquez pour la choisir.</p>
		{/if}
		<div class="at-legende">
			<div class="vue__tete">
				<p class="at-legende__titre">{couche.unite}</p>
				{#if couche.methode}<Methode id="carte-{couche.slug}" titre={couche.titre} lignes={couche.methode} />{/if}
			</div>
			{#if couche.mode === 'aplats'}
				{#each couche.classes as c (c.libelle)}
					<div class="at-legende__ligne">
						<span class="at-legende__case" style:background="var({c.teinte})"></span>
						<span class="num">{c.libelle}</span>
						<span class="at-legende__compte">{c.n}</span>
					</div>
				{/each}
			{:else}
				<div class="reperes-symboles">
					{#each REPERES as r (r.v)}
						<span><i style:width="{r.r / 4}px" style:height="{r.r / 4}px"></i>{formaterNombre(r.v)}</span>
					{/each}
				</div>
				<p class="legende">La surface du cercle est proportionnelle à la valeur.</p>
			{/if}
			{#each couche.etats as e (e.mot)}
				<div class="at-legende__ligne">
					<span class="at-legende__case" class:case-secret={e.mot === 'Secret statistique'} class:case-absent={e.mot !== 'Secret statistique'}></span>
					<span>{e.mot}</span>
					<span class="at-legende__compte">{e.n}</span>
				</div>
			{/each}
		</div>
		{#if couche.fiche}
			<p class="carte-fiche"><a href={lienIndicateur(couche.fiche)}>Définition et valeurs de l'indicateur</a></p>
		{/if}
	</aside>
</div>

<details class="vue__tableau carte-liste" bind:open={listeOuverte}>
	<summary>Voir toutes les communes en liste</summary>
	{#if listeOuverte}
		<p class="legende">Par ordre alphabétique : le service ne publie aucun classement de communes.</p>
		<ul class="membres">
			{#each alphabetique as c (c.c)}
				<li><a href={lienTerritoire('commune', c.s)}>{c.n}</a> <span class="legende num">{valeurDe(c.c)}</span></li>
			{/each}
		</ul>
	{/if}
</details>

<p class="legende attribution">
	Contours : data.gouv.fr, d'après Admin Express (IGN), licence ODbL. Valeurs : {couche.source}.
	Classes établies sur les communes du département.
</p>
