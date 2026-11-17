<script>
	// Schéma des liens d'une commune ou d'une intercommunalité (demande de T du 17 novembre) : à quels groupements elle
	// appartient, directement ou par un autre groupement, avec ses sièges ; le département et la région, qui exercent
	// leurs compétences propres sans tutelle ; les services de l'État qui contrôlent ses actes et tiennent ses comptes.
	// Tout vient du registre des groupements, du répertoire des élus et du droit cité : aucune relation déduite.
	import Provenance from './Provenance.svelte';

	let { liens, acteurs, commun, type, lien, montrer, perimetre = null } = $props();

	const acteur = (id) => (id ? (acteurs[id] ?? commun.acteurs[id] ?? null) : null);
	const ids = $derived(new Set(liens.groupements.map((g) => g.acteur)));
	// Un groupement rejoint « par » un autre se range sous lui ; sans parent présent, il reste au premier niveau.
	const enfants = (id) => liens.groupements.filter((g) => g.par.includes(id));
	const racine = (g) => !g.par.length || !g.par.some((p) => ids.has(p));
	const intercommunalites = $derived(liens.groupements.filter((g) => g.fiscalite_propre && racine(g)));
	const syndicats = $derived(liens.groupements.filter((g) => !g.fiscalite_propre && racine(g)));
	const soi = $derived(acteur(liens.soi.acteur));
	const pluriel = (n, mot) => `${n.toLocaleString('fr-FR')} ${mot}${n > 1 ? 's' : ''}`;
	const date = (iso) => (iso && iso.length >= 10 ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}` : iso);
	const peutMontrer = (a) => a && !a.tout && (a.communes?.length ?? 0) > 0;
	const montre = (a) => perimetre?.id === a?.id;
	const basculer = (a) => montrer(montre(a) ? null : { id: a.id, nom: a.nom, codes: a.communes });
	const delegues = (g) =>
		g.sieges ? `${pluriel(g.sieges, type === 'commune' && g.fiscalite_propre ? 'siège' : 'délégué')}${type === 'commune' && g.fiscalite_propre ? ' au conseil' : ''}` : null;
</script>

{#snippet personnes(liste)}
	{#each liste ?? [] as p (p.nom)}
		<p class="noeud__personne">
			<span>{p.fonction} : <b>{p.nom}</b>{p.depuis ? `, depuis le ${date(p.depuis)}` : ''}</span>
			{#if p.hatvp}<a href={p.hatvp} rel="external noopener">Déclarations à la HATVP</a>{/if}
		</p>
	{/each}
{/snippet}

{#snippet groupement(g, profondeur)}
	{@const a = acteur(g.acteur)}
	<li class="noeud" class:noeud--epci={g.fiscalite_propre} class:noeud--compact={profondeur > 0 || !g.fiscalite_propre}>
		<header class="noeud__tete">
			<span class="noeud__nom">{#if a?.page?.slug}<a href={lien(a.page.type, a.page.slug)}>{a.nom}</a>{:else}{a?.nom ?? g.acteur}{/if}</span>
			<small>{a?.nature}{a?.a_la_carte ? ' · à la carte' : ''}{delegues(g) ? ` · ${delegues(g)}` : ''}</small>
		</header>
		{@render personnes(g.personnes)}
		{#if g.politiques.length}
			<p class="noeud__texte">
				{pluriel(g.competences, 'compétence')} au registre ; en lien avec : {g.politiques.join(', ')}.
			</p>
		{:else if g.competences}
			<p class="noeud__texte">{pluriel(g.competences, 'compétence')} au registre.</p>
		{/if}
		{#if peutMontrer(a)}
			<button type="button" class="noeud__carte" aria-pressed={montre(a)} onclick={() => basculer(a)}>{montre(a) ? 'Ne plus montrer' : `Voir ses ${pluriel(a.communes.length, 'commune')} sur la carte`}</button>
		{/if}
		{#if enfants(g.acteur).length}
			<p class="noeud__sous">Par {a?.nom ?? 'ce groupement'}, qui en est membre :</p>
			<ul class="noeud__enfants">
				{#each enfants(g.acteur) as e (e.acteur)}{@render groupement(e, profondeur + 1)}{/each}
			</ul>
		{/if}
	</li>
{/snippet}

<div class="liens">
	<ol class="liens__etages">
		<li class="etage">
			<h3 class="etage__titre">{type === 'commune' ? 'La commune' : "L'intercommunalité"}</h3>
			<article class="noeud noeud--soi">
				<header class="noeud__tete"><span class="noeud__nom">{soi?.nom}</span><small>{soi?.nature}</small></header>
				<p class="noeud__texte">{liens.soi.texte}</p>
				{@render personnes(liens.soi.personnes)}
			</article>
		</li>

		{#if intercommunalites.length}
			<li class="arete">
				<span>Membre{intercommunalites[0].sieges ? ` : ${delegues(intercommunalites[0])}` : ''}</span>
				{#if liens.rapport}<small>Reçoit son rapport annuel d'activité, présenté au conseil municipal.</small>{/if}
			</li>
			<li class="etage">
				<h3 class="etage__titre">Intercommunalité à fiscalité propre</h3>
				<ul class="etage__noeuds">{#each intercommunalites as g (g.acteur)}{@render groupement(g, 0)}{/each}</ul>
			</li>
		{/if}

		{#if syndicats.length}
			<li class="arete"><span>Membre directement</span><small>Délégués désignés par {type === 'commune' ? 'le conseil municipal' : 'le conseil communautaire'}.</small></li>
			<li class="etage">
				<h3 class="etage__titre">Syndicats et autres groupements</h3>
				<ul class="etage__noeuds">{#each syndicats as g (g.acteur)}{@render groupement(g, 0)}{/each}</ul>
			</li>
		{/if}

		<li class="arete arete--libre"><span>Sans tutelle</span><small>{liens.sans_tutelle.texte}</small></li>
		<li class="etage">
			<h3 class="etage__titre">Département et région</h3>
			<ul class="etage__noeuds etage__noeuds--deux">
				{#each liens.collectivites as c (c.acteur)}
					{@const a = acteur(c.acteur)}
					<li class="noeud noeud--compact">
						<header class="noeud__tete">
							<span class="noeud__nom">{#if a?.page?.slug}<a href={lien(a.page.type, a.page.slug)}>{a.nom}</a>{:else}{a?.nom}{/if}</span>
						</header>
						<p class="noeud__texte">{c.texte}</p>
						{@render personnes(c.personnes)}
					</li>
				{/each}
			</ul>
			<p class="noeud__fondement">{liens.sans_tutelle.fondement}</p>
		</li>

		<li class="arete arete--etat"><span>Contrôle et comptes</span><small>Les services de l'État ne décident pas à la place de la collectivité : ils vérifient et paient.</small></li>
		<li class="etage">
			<h3 class="etage__titre">État</h3>
			<ul class="etage__noeuds">
				{#each liens.etat as e (e.acteur)}
					{@const a = acteur(e.acteur)}
					<li class="noeud noeud--compact noeud--droit">
						<header class="noeud__tete"><span class="noeud__nom">{a?.nom}</span><small>{a?.nature}</small></header>
						<p class="noeud__texte">{e.texte}</p>
						<p class="noeud__fondement">{e.fondement}</p>
					</li>
				{/each}
			</ul>
		</li>
	</ol>
	<p class="legende">
		<Provenance famille={commun.sources.S342?.famille} familles={commun.familles} /> Adhésions, sièges et compétences : registre des groupements (BANATIC) ;
		présidents : répertoire national des élus. <Provenance famille="droit" familles={commun.familles} /> Rôles de l'État et absence de tutelle : textes cités.
		Les arrêtés de délégation et les conventions entre collectivités sont des pièces locales.
	</p>
</div>

<style>
	.liens__etages {
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.etage__titre {
		margin: 0 0 6px;
		font-size: 12px;
		font-weight: 700;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--encre-2);
	}
	.etage__noeuds,
	.noeud__enfants {
		display: flex;
		flex-direction: column;
		gap: 6px;
		margin: 0;
		padding: 0;
		list-style: none;
	}
	.etage__noeuds--deux {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
	}
	.noeud {
		padding: 8px 10px;
		border: 1px solid var(--filet);
		border-radius: 6px;
		background: var(--surface);
	}
	.noeud--soi {
		border: 2px solid var(--encre);
	}
	.noeud--epci {
		border-color: var(--encre-2);
	}
	.noeud--droit {
		border-color: transparent;
		background: var(--surface-sourde);
	}
	.noeud__tete {
		display: flex;
		flex-direction: column;
	}
	.noeud__nom {
		font-weight: 700;
		line-height: 1.3;
	}
	.noeud--compact .noeud__nom {
		font-size: 14px;
	}
	.noeud__tete small {
		font-size: 12px;
		color: var(--encre-3);
	}
	.noeud__texte,
	.noeud__personne {
		margin: 4px 0 0;
		font-size: 13px;
		line-height: 1.4;
	}
	.noeud__personne {
		display: flex;
		flex-wrap: wrap;
		gap: 2px 8px;
	}
	.noeud__personne a {
		font-size: 12px;
	}
	.noeud__fondement {
		margin: 4px 0 0;
		font: italic 12px/1.4 var(--font-serif);
		color: var(--encre-2);
	}
	.noeud__fondement::before {
		content: '§ ';
		font-style: normal;
		font-weight: 700;
	}
	.noeud__carte {
		margin-top: 6px;
		padding: 2px 0;
		border: 0;
		background: none;
		color: var(--encre-2);
		font: 600 12px var(--font-sans);
		text-decoration: underline;
		cursor: pointer;
	}
	.noeud__carte[aria-pressed='true'] {
		color: var(--encre);
	}
	.noeud__sous {
		margin: 8px 0 4px;
		font-size: 12px;
		color: var(--encre-3);
	}
	/* Un groupement rejoint par un autre : en retrait, rattaché par un filet. */
	.noeud__enfants {
		padding-left: 10px;
		border-left: 2px solid var(--filet);
	}
	/* L'arête entre deux étages : un trait vertical et ce qu'il signifie, écrit. */
	.arete {
		position: relative;
		display: flex;
		flex-direction: column;
		margin: 2px 0 2px 14px;
		padding: 8px 0 8px 16px;
		border-left: 2px solid var(--encre-2);
		font-size: 12.5px;
		line-height: 1.35;
	}
	.arete span {
		font-weight: 700;
		color: var(--encre);
	}
	.arete small {
		font-size: 12px;
		color: var(--encre-3);
	}
	.arete--libre {
		border-left-style: dashed;
		border-left-color: var(--encre-3);
	}
	.arete--etat {
		border-left-style: dotted;
	}
</style>
