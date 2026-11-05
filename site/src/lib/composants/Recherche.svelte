<script>
	// Recherche d'un territoire : combobox à liste de suggestions (motif ARIA « combobox » de l'APG, W3C).
	// Le nombre de résultats est annoncé par une zone de statut (RGAA 7.5, WCAG 4.1.3).
	import { goto } from '$app/navigation';
	import { lienTerritoire } from '../liens.js';
	import { formaterNombre, normaliser } from '../texte.js';

	let { index } = $props();
	const MAX = 8;
	const entrees = $derived(
		index.map((e) => ({
			...e,
			cle: normaliser(e.n),
			mots: normaliser(e.n).split(' '),
			cps: String(e.cp ?? '').split(/[\s,]+/).filter(Boolean),
			// Une ancienne commune mène à sa commune actuelle, qui affiche un bandeau (RG06).
			href:
				e.t === 'ancienne'
					? `${lienTerritoire('commune', e.s)}?depuis=${encodeURIComponent(e.n)}`
					: lienTerritoire(e.t, e.s)
		}))
	);

	let saisie = $state('');
	let ouvert = $state(false);
	let actif = $state(-1);

	function chercher(texte) {
		const q = normaliser(texte);
		if (q.length < 2) return { liste: [], total: 0, plafond: MAX };
		const termes = q.split(' ');
		// Un code postal complet renvoie toutes ses communes, sans plafond (F-TRO-01).
		const plafond = /^\d{5}$/.test(q) ? Infinity : MAX;
		const trouves = [];
		for (const e of entrees) {
			let score = 0;
			if (/^\d+$/.test(q)) {
				// Par code, une ancienne commune doublerait sa commune actuelle : seules les actuelles répondent.
				if (e.t !== 'ancienne' && (e.c.startsWith(q) || e.cps.some((cp) => cp.startsWith(q)))) score = 1;
			} else if (e.cle.startsWith(q)) score = 4;
			else if (e.mots.some((m) => m.startsWith(q))) score = 3;
			else if (termes.every((t) => e.mots.some((m) => m.startsWith(t)))) score = 2;
			else if (e.cle.includes(q)) score = 1;
			if (score) trouves.push({ e, score });
		}
		// Pertinence, puis taille : « Saint » propose d'abord les communes les plus peuplées.
		trouves.sort((a, b) => b.score - a.score || (b.e.p ?? 0) - (a.e.p ?? 0) || a.e.n.localeCompare(b.e.n, 'fr'));
		return { liste: trouves.slice(0, plafond).map((t) => t.e), total: trouves.length, plafond };
	}

	const resultats = $derived(chercher(saisie));
	const statut = $derived.by(() => {
		if (normaliser(saisie).length < 2) return '';
		if (!resultats.total) return 'Aucun territoire ne correspond.';
		const n = resultats.total;
		const montres = Math.min(n, resultats.plafond);
		return `${n} territoire${n > 1 ? 's' : ''} trouvé${n > 1 ? 's' : ''}${n > montres ? `, ${montres} affichés : précisez la saisie` : ''}. Flèches haut et bas pour parcourir.`;
	});

	function saisir() {
		ouvert = true;
		actif = -1;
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
			const cible = resultats.liste[actif >= 0 ? actif : n === 1 ? 0 : -1];
			if (cible) {
				ev.preventDefault();
				goto(cible.href);
			}
		} else if (ev.key === 'Escape') {
			if (ouvert && n) ouvert = false;
			else saisie = '';
			actif = -1;
		}
	}
</script>

<form class="at-recherche" role="search" onsubmit={(ev) => ev.preventDefault()}>
	<label for="recherche-territoire">Rechercher une commune ou une intercommunalité</label>
	<p class="legende" id="recherche-aide">Nom, code postal ou code officiel. Exemple : Montbard, 21500, 21425.</p>
	<div class="at-recherche__champ">
		<svg aria-hidden="true" viewBox="0 0 24 24" width="20" height="20"
			><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="1.8" /><path
				d="m20 20-4-4"
				stroke="currentColor"
				stroke-width="1.8"
			/></svg
		>
		<input
			id="recherche-territoire"
			type="text"
			role="combobox"
			autocomplete="off"
			spellcheck="false"
			aria-autocomplete="list"
			aria-expanded={ouvert && resultats.liste.length > 0}
			aria-controls="recherche-liste"
			aria-activedescendant={actif >= 0 ? `option-${resultats.liste[actif]?.c}` : undefined}
			aria-describedby="recherche-aide"
			bind:value={saisie}
			oninput={saisir}
			onkeydown={clavier}
			onblur={() => setTimeout(() => (ouvert = false), 150)}
			onfocus={() => (ouvert = true)}
		/>
	</div>
	<ul class="at-recherche__liste" id="recherche-liste" role="listbox" aria-label="Suggestions" hidden={!(ouvert && resultats.liste.length)}>
		{#each resultats.liste as e, i (e.t + e.c)}
			<!-- svelte-ignore a11y_click_events_have_key_events : le clavier est géré par le champ (aria-activedescendant) -->
			<li
				id="option-{e.c}"
				class="at-recherche__option"
				role="option"
				aria-selected={i === actif}
				onmousedown={(ev) => ev.preventDefault()}
				onclick={() => goto(e.href)}
			>
				<span>{e.n}</span>
				<small>
					{#if e.t === 'commune' && /^\d+$/.test(normaliser(saisie)) && e.c.startsWith(normaliser(saisie))}Commune · code officiel {e.c} · {formaterNombre(e.p)} hab.{:else if e.t === 'commune'}Commune · {e.cps.join(', ')} · {formaterNombre(e.p)} hab.{:else if e.t === 'ancienne'}Ancienne commune, aujourd'hui {e.a}{:else}Intercommunalité · {formaterNombre(e.p)} hab.{/if}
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
		z-index: 10;
	}
	.at-recherche__liste[hidden] {
		display: none;
	}
</style>
