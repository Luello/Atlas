<script>
	// Kit « analyse des besoins sociaux » (F-DOC-02) : le socle statistique d'une ABS, partie par partie. Les blocs
	// viennent du serveur (phrases par modèles, tableaux sourcés) ; ici on choisit les parties, on lit l'aperçu, puis on
	// exporte en Word, on imprime ou on copie. Les parties qualitatives restent « à compléter » : rien n'est rédigé.
	import { enregistrerDocx } from '../docx.js';
	import { lienProduire } from '../liens.js';
	import { dateLongue } from '../texte.js';

	let { t, d } = $props();
	const miseAJour = $derived(t.cartouche.mise_a_jour);
	let retenues = $state(null);
	let etat = $state('');
	const choix = $derived(retenues ?? new Set([...d.parties.map((p) => p.id), ...d.aCompleter.map((p) => p.id)]));
	const perimetre = $derived(t.type === 'commune' ? 'CCAS' : 'CIAS');

	const blocs = $derived.by(() => {
		const sortie = [
			{ type: 'titre', niveau: 1, texte: `Analyse des besoins sociaux · ${t.nom}` },
			{ type: 'note', texte: `Socle statistique préparé avec Territoires (prototype)${miseAJour ? `, données du ${dateLongue(miseAJour)}` : ''}. Chaque chiffre porte sa source et son année ; les textes sont composés par des modèles de phrases.` },
			{ type: 'paragraphe', texte: d.resume.join(' ') }
		];
		let n = 0;
		for (const p of d.parties) {
			if (!choix.has(p.id)) continue;
			n += 1;
			sortie.push({ type: 'titre', niveau: 2, texte: `${n}. ${p.titre}` }, ...p.blocs);
			if (p.sources.length) sortie.push({ type: 'note', texte: `Sources : ${p.sources.join(' ; ')}.` });
		}
		for (const p of d.aCompleter) {
			if (!choix.has(p.id)) continue;
			n += 1;
			sortie.push({ type: 'titre', niveau: 2, texte: `${n}. ${p.titre}` }, { type: 'a_completer', texte: p.texte });
		}
		return sortie;
	});

	const enTexte = (bs) =>
		bs
			.map((b) => {
				if (b.type === 'tableau') return [b.titre, ...[b.entetes, ...b.lignes].map((l) => l.join('\t')), b.source ? `Source : ${b.source}` : ''].filter(Boolean).join('\n');
				if (b.type === 'a_completer') return `À compléter : ${b.texte}`;
				return b.texte;
			})
			.join('\n\n');

	function basculer(id) {
		const s = new Set(choix);
		s.has(id) ? s.delete(id) : s.add(id);
		retenues = s;
	}
	async function copier() {
		try {
			await navigator.clipboard.writeText(enTexte(blocs));
			etat = 'Document copié, avec ses sources. Les tableaux se collent en tableaux.';
		} catch {
			etat = 'Copie refusée par le navigateur : sélectionnez le texte de l’aperçu.';
		}
	}
	function telecharger() {
		enregistrerDocx(`${t.slug}-analyse-des-besoins-sociaux`, blocs);
		etat = 'Document Word enregistré.';
	}
</script>

<header class="page-tete ecran">
	<div>
		<p class="surtitre"><a href={lienProduire(t.type, t.slug)}>Produire</a></p>
		<h1 class="serif">Analyse des besoins sociaux</h1>
		<p class="chapo">Le socle statistique de l'analyse que le {perimetre} conduit après chaque renouvellement du conseil : les chiffres de chaque partie, sourcés et datés, prêts à reprendre. Les besoins exprimés, l'offre existante et les orientations restent à écrire par vos soins.</p>
	</div>
</header>

<section class="bloc ecran" aria-labelledby="abs-parties">
	<h2 id="abs-parties">Parties du document</h2>
	<div class="kit-choix">
		<fieldset>
			<legend>Remplies à partir des données</legend>
			{#each d.parties as p (p.id)}
				<label><input type="checkbox" checked={choix.has(p.id)} onchange={() => basculer(p.id)} /> {p.titre}</label>
			{/each}
		</fieldset>
		<fieldset>
			<legend>À compléter par le {perimetre}</legend>
			{#each d.aCompleter as p (p.id)}
				<label><input type="checkbox" checked={choix.has(p.id)} onchange={() => basculer(p.id)} /> {p.titre}</label>
			{/each}
		</fieldset>
	</div>
	<div class="actions">
		<button class="at-btn at-btn--principal" type="button" onclick={telecharger}>Télécharger (Word)</button>
		<button class="at-btn at-btn--secondaire" type="button" onclick={() => window.print()}>Imprimer ou PDF</button>
		<button class="at-btn at-btn--secondaire" type="button" onclick={copier}>Copier le texte</button>
		<span class="legende" role="status">{etat}</span>
	</div>
</section>

<section class="bloc apercu" aria-label="Aperçu du document">
	{#each blocs as b, i (i)}
		{#if b.type === 'titre' && b.niveau === 1}
			<h2 class="serif">{b.texte}</h2>
		{:else if b.type === 'titre'}
			<h3>{b.texte}</h3>
		{:else if b.type === 'paragraphe'}
			<p>{b.texte}</p>
		{:else if b.type === 'note'}
			<p class="legende">{b.texte}</p>
		{:else if b.type === 'a_completer'}
			<p class="a-completer">À compléter : {b.texte}</p>
		{:else if b.type === 'tableau'}
			<div class="defile">
				<table class="at-tableau">
					<caption>{b.titre}</caption>
					<thead><tr>{#each b.entetes as e, j (j)}<th scope="col">{e}</th>{/each}</tr></thead>
					<tbody>{#each b.lignes as l, k (k)}<tr>{#each l as c, j (j)}{#if j === 0}<th scope="row">{c}</th>{:else}<td class="num">{c}</td>{/if}{/each}</tr>{/each}</tbody>
				</table>
			</div>
			{#if b.source}<p class="legende">Source : {b.source}.</p>{/if}
		{/if}
	{/each}
</section>

<style>
	.apercu h3 {
		margin-top: 1.5rem;
	}
	.apercu caption {
		text-align: left;
		font-weight: 600;
		padding-bottom: 0.25rem;
	}
	.a-completer {
		background: color-mix(in srgb, currentColor 6%, transparent);
		border-left: 3px solid currentColor;
		padding: 0.5rem 0.75rem;
		font-style: italic;
	}
	@media print {
		.ecran {
			display: none;
		}
	}
</style>
