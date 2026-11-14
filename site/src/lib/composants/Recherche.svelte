<script>
	// Recherche globale : combobox à liste de suggestions (motif ARIA « combobox » de l'APG, W3C).
	// Le nombre de résultats est annoncé par une zone de statut (RGAA 7.5, WCAG 4.1.3).
	// L'index n'est chargé qu'à la première utilisation, pour ne pas alourdir chaque page (H2).
	// Avec `theme`, la recherche se limite aux territoires et mène directement à ce thème.
	import { goto } from '$app/navigation';
	import { resolve } from '$app/paths';
	import { onMount } from 'svelte';
	import { lienCentreTheme, lienIndicateur, lienTerritoire, lienTheme } from '../liens.js';
	import { formaterNombre, normaliser } from '../texte.js';

	let { ident = 'recherche', compact = false, theme = null, etiquette = null } = $props();
	const MAX = 8;
	// L'index est préparé dès son arrivée, hors de toute interaction : la première frappe n'a plus rien à calculer (INP).
	let entrees = $state([]);
	let demande = false;
	async function charger() {
		if (demande) return;
		demande = true;
		const r = await fetch(resolve('/recherche.json'));
		const index = await r.json();
		entrees = index
			.filter((e) => !theme || e.t === 'commune' || e.t === 'epci' || e.t === 'departement')
			.map((e) => ({
				...e,
				cle: normaliser(e.n),
				mots: normaliser(e.n).split(' '),
				cps: String(e.cp ?? '').split(/[\s,]+/).filter(Boolean)
			}));
	}

	function adresse(e) {
		if (theme) return lienTheme(e.t, e.s, theme);
		// Une ancienne commune mène à sa commune actuelle, qui affiche un bandeau (RG06).
		if (e.t === 'ancienne') return `${lienTerritoire('commune', e.s)}?depuis=${encodeURIComponent(e.n)}`;
		if (e.t === 'theme') return lienCentreTheme(e.s);
		if (e.t === 'indicateur') return lienIndicateur(e.s);
		return lienTerritoire(e.t, e.s);
	}

	let saisie = $state('');
	let ouvert = $state(false);
	let actif = $state(-1);
	let champ = $state();

	// Une saisie commencée avant le chargement du script ne déclenche aucun événement : on la reprend ici.
	onMount(() => {
		if (document.activeElement === champ || champ.value) {
			saisie = champ.value;
			ouvert = true;
			charger();
		}
	});

	function chercher(texte) {
		const q = normaliser(texte);
		if (q.length < 2) return { liste: [], total: 0, plafond: MAX };
		const termes = q.split(' ');
		// Un code postal complet renvoie toutes ses communes, sans plafond (F-TRO-01).
		const plafond = /^\d{5}$/.test(q) ? Infinity : MAX;
		const trouves = [];
		const prime = { commune: 0.2, epci: 0.1, departement: 0.25, theme: 0.3, ancienne: 0, indicateur: -0.1 };
		for (const e of entrees) {
			let score = 0;
			if (/^\d+$/.test(q)) {
				// Par code, une ancienne commune doublerait sa commune actuelle : seules les actuelles répondent.
				if ((e.t === 'commune' || e.t === 'epci') && (e.c.startsWith(q) || e.cps.some((cp) => cp.startsWith(q)))) score = 1;
			} else if (e.cle.startsWith(q)) score = 4;
			else if (e.mots.some((m) => m.startsWith(q))) score = 3;
			else if (termes.every((t) => e.mots.some((m) => m.startsWith(t)))) score = 2;
			else if (e.cle.includes(q)) score = 1;
			if (score) trouves.push({ e, score: score + prime[e.t] });
		}
		// Pertinence, puis taille : « Saint » propose d'abord les communes les plus peuplées.
		trouves.sort((a, b) => b.score - a.score || (b.e.p ?? 0) - (a.e.p ?? 0) || a.e.n.localeCompare(b.e.n, 'fr'));
		return { liste: trouves.slice(0, plafond).map((t) => t.e), total: trouves.length, plafond };
	}

	const resultats = $derived(chercher(saisie));
	const statut = $derived.by(() => {
		if (normaliser(saisie).length < 2) return '';
		if (!resultats.total) return 'Aucun résultat.';
		const n = resultats.total;
		const montres = Math.min(n, resultats.plafond);
		return `${n} résultat${n > 1 ? 's' : ''}${n > montres ? `, ${montres} affichés : précisez la saisie` : ''}. Flèches haut et bas pour parcourir.`;
	});

	function aller(href) {
		saisie = '';
		ouvert = false;
		actif = -1;
		goto(href);
	}

	function saisir() {
		ouvert = true;
		actif = -1;
		charger();
	}

	function clavier(ev) {
		const n = resultats.liste.length;
		if (ev.key === 'ArrowDown') {
			ev.preventDefault();
			ouvert = true;
			if (n) actif = (actif + 1) % n;
		} else if (ev.key === 'ArrowUp') {
			ev.preventDefault();
			if (n) actif = actif <= 0 ? n - 1 : actif - 1;
		} else if (ev.key === 'Enter') {
			// Entrée valide la suggestion active, ou la première : c'est le geste attendu.
			const cible = resultats.liste[actif >= 0 ? actif : 0];
			if (cible) {
				ev.preventDefault();
				aller(adresse(cible));
			}
		} else if (ev.key === 'Escape') {
			if (ouvert && n) ouvert = false;
			else saisie = '';
			actif = -1;
		}
	}
	const NOMS = { theme: 'Thème', indicateur: 'Indicateur' };
</script>

<form class="at-recherche" class:compacte={compact} role="search" onsubmit={(ev) => ev.preventDefault()}>
	<label for={ident} class:sr-only={compact}>{etiquette ?? 'Rechercher un territoire, un thème ou un indicateur'}</label>
	{#if !compact}<p class="legende" id="{ident}-aide">{theme ? 'Nom, code postal ou code officiel.' : 'Nom, code postal ou code officiel. Exemple : Montbard, 21500, logement.'}</p>{/if}
	<div class="at-recherche__champ">
		<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"
			><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.8" /><path
				d="m20 20-4-4"
				stroke="currentColor"
				stroke-width="1.8"
			/></svg
		>
		<input
			id={ident}
			bind:this={champ}
			type="text"
			role="combobox"
			autocomplete="off"
			spellcheck="false"
			placeholder={compact ? 'Rechercher' : undefined}
			aria-autocomplete="list"
			aria-expanded={ouvert && resultats.liste.length > 0}
			aria-controls="{ident}-liste"
			aria-activedescendant={actif >= 0 ? `${ident}-option-${resultats.liste[actif]?.t}-${resultats.liste[actif]?.c}` : undefined}
			aria-describedby={compact ? undefined : `${ident}-aide`}
			bind:value={saisie}
			oninput={saisir}
			onkeydown={clavier}
			onblur={() => setTimeout(() => (ouvert = false), 150)}
			onfocus={() => {
				ouvert = true;
				charger();
			}}
		/>
		{#if compact}<kbd aria-hidden="true">/</kbd>{/if}
	</div>
	<ul class="at-recherche__liste" id="{ident}-liste" role="listbox" aria-label="Suggestions" hidden={!(ouvert && resultats.liste.length)}>
		{#each resultats.liste as e, i (e.t + e.c)}
			<!-- svelte-ignore a11y_click_events_have_key_events : le clavier est géré par le champ (aria-activedescendant) -->
			<li
				id="{ident}-option-{e.t}-{e.c}"
				class="at-recherche__option"
				role="option"
				aria-selected={i === actif}
				onmousedown={(ev) => ev.preventDefault()}
				onclick={() => aller(adresse(e))}
			>
				<span>{e.n}</span>
				<small>
					{#if NOMS[e.t]}{NOMS[e.t]}{e.e ? ` · ${e.e}` : ''}{:else if e.t === 'commune' && /^\d+$/.test(normaliser(saisie)) && e.c.startsWith(normaliser(saisie))}Commune · code officiel {e.c} · {formaterNombre(e.p)} hab.{:else if e.t === 'commune'}Commune · {e.cps.join(', ')} · {formaterNombre(e.p)} hab.{:else if e.t === 'ancienne'}Ancienne commune, aujourd'hui {e.a}{:else if e.t === 'departement'}Département · {formaterNombre(e.p)} hab.{:else}Intercommunalité · {formaterNombre(e.p)} hab.{/if}
				</small>
			</li>
		{/each}
	</ul>
	<p class="sr-only" role="status" aria-live="polite">{statut}</p>
</form>

<style>
	.at-recherche {
		max-width: 640px;
	}
	.at-recherche p.legende {
		margin: -2px 0 4px;
	}
	.at-recherche__champ svg {
		color: var(--encre-2);
		flex: none;
	}
	.at-recherche__liste {
		position: absolute;
		top: 100%;
		left: 0;
		right: 0;
		margin-top: 4px;
		z-index: 30;
		max-height: 60vh;
		overflow-y: auto;
	}
	.at-recherche__liste[hidden] {
		display: none;
	}
	.compacte {
		width: min(100%, 280px);
	}
	.compacte .at-recherche__champ {
		min-height: 40px;
		border-width: 1px;
		border-color: var(--filet-fort);
		padding: 0 10px;
	}
	.compacte input {
		font-size: 15px;
	}
	.compacte .at-recherche__liste {
		min-width: min(92vw, 400px);
		left: auto;
	}
	kbd {
		font: 600 12px var(--font-sans);
		color: var(--encre-3);
		border: 1px solid var(--filet);
		border-radius: var(--rayon-s);
		padding: 1px 6px;
	}
</style>
