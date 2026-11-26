<script>
	// Politiques publiques lues par acteur (demande de T du 16 novembre) : pour la politique choisie, qui exerce la
	// compétence, l'assemblée qui délibère, ce qui est présent sur le territoire et le financement. Le contrôle des actes
	// et des comptes vaut pour toutes les politiques : il est dans le schéma des liens (demande de T du 17 novembre) ; les
	// représentants d'intérêts, déclarés pour tout le département, n'apparaissent que sur sa page. Chaque élément dit d'où
	// il vient (registre, statistique, déclaration, règle de droit, document local) par sa marque de provenance.
	// Aucun classement (RG20) : les acteurs sont rangés par rôle, puis par ordre alphabétique. Contacts institutionnels
	// seulement (RG31) ; initiales au lieu de photos ; lien vers la page de l'élu à la HATVP, jamais le contenu.
	import Provenance from './Provenance.svelte';

	// `seules` : les politiques d'une question de la carte (registre des questions) ; la chaîne s'ouvre sur la première.
	let { x, commun, lien, montrer, perimetre = null, seules = null } = $props();

	const departement = $derived(x.territoire?.type === 'departement');
	const ROLES = $derived(
		commun.roles.filter((r) => r.id !== 'controle' && (r.id !== 'influence' || departement)).map((r) => [r.id, r])
	);
	let choisie = $state(null);
	const offertes = $derived(seules?.length ? x.politiques.filter((p) => seules.includes(p.id)) : x.politiques);
	const pol = $derived(offertes.find((p) => p.id === choisie) ?? offertes[0] ?? x.politiques[0]);
	const definition = $derived(commun.politiques[pol.id]);
	const acteur = (id) => (id ? (x.acteurs[id] ?? commun.acteurs[id] ?? null) : null);
	const tous = (role) => (role === 'influence' ? (commun.influence[pol.id] ?? []) : (pol.chaine[role] ?? []));
	// Une mesure que les registres chargés ne donnent pas encore se résume en une ligne, sous la rubrique.
	const elements = (role) => tous(role).filter((e) => e.etat !== 'pas_encore');
	const enAttente = (role) => tous(role).filter((e) => e.etat === 'pas_encore');
	const famille = (source) => (source === 'droit' ? 'droit' : (commun.sources[source]?.famille ?? null));
	const producteur = (source) => (source === 'droit' ? null : (commun.sources[source]?.producteur ?? null));
	const date = (iso) => (iso && iso.length >= 10 ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}` : iso);
	function initiales(nom) {
		const mots = nom.trim().split(/\s+/);
		const famille = mots.find((m) => m === m.toUpperCase() && /\p{L}/u.test(m)) ?? mots[mots.length - 1];
		return `${mots[0]?.[0] ?? ''}${famille?.[0] ?? ''}`.toUpperCase();
	}
	const peutMontrer = (a) => a && !a.tout && (a.communes?.length ?? 0) > 0;
	const montre = (a) => perimetre?.id === a?.id;
	function basculer(a) {
		montrer(montre(a) ? null : { id: a.id, nom: a.nom, codes: a.communes });
	}
	// Une pièce versée se range sous le premier rôle qu'elle éclaire (une convention : met en œuvre, avant finance).
	const premierRole = (type) => ROLES.find(([id]) => (commun.a_verser[id] ?? []).includes(type))?.[0];
	const pieces = (role) => (pol.pieces ?? []).filter((p) => premierRole(p.type) === role);
	const telephone = (n) => `tel:${n.replace(/[^\d+]/g, '')}`;
	// En bref : qui détient la compétence, qui délibère, combien chacun dépense, qui agit sur le territoire. Les noms et
	// les montants sont ceux de la chaîne détaillée plus bas, rien de plus.
	const noms = (liste) => [...new Set(liste.flatMap((e) => [e.acteur, ...(e.acteurs ?? [])]).map((id) => acteur(id)?.nom).filter(Boolean))];
	const montant = (e) => {
		const m = /:\s*(.+?)\s*\(/.exec(e.texte ?? '');
		return m ? `${m[1]}${e.periode ? ` en ${e.periode}` : ''}` : e.texte;
	};
	const bref = $derived([
		{ id: 'competent', titre: 'Compétence', lignes: noms(elements('competent')) },
		{ id: 'decide', titre: 'Décision', lignes: elements('decide').flatMap((e) => (e.personnes?.length ? e.personnes.map((p) => `${acteur(e.acteur)?.nom ?? ''} · ${p.fonction}`) : [acteur(e.acteur)?.nom].filter(Boolean))) },
		{ id: 'finance', titre: 'Dépenses', lignes: elements('finance').filter((e) => e.acteur && acteur(e.acteur)).map((e) => `${acteur(e.acteur).nom} : ${montant(e)}`) },
		{ id: 'met_en_oeuvre', titre: 'Sur le terrain', lignes: noms(elements('met_en_oeuvre')) }
	].filter((r) => r.lignes.length));
</script>

<div class="chaine">
	{#if offertes.length > 1}
		<div class="chaine__choix" role="group" aria-label="Politique publique">
			{#each offertes as p (p.id)}<button type="button" aria-pressed={p.id === pol.id} onclick={() => (choisie = p.id)}>{p.titre}</button>{/each}
		</div>
	{:else if !seules?.length}
		<label class="chaine__politiques">
			<span>Politique publique</span>
			<select value={pol.id} onchange={(ev) => (choisie = ev.currentTarget.value)}>
				{#each x.politiques as p (p.id)}<option value={p.id}>{p.titre}</option>{/each}
			</select>
		</label>
	{:else}
		<p class="chaine__pol">{pol.titre}</p>
	{/if}
	<p class="chaine__resume">{pol.resume}</p>
	{#if bref.length}
		<dl class="chaine__bref" aria-label="En bref">
			{#each bref as r (r.id)}
				<div>
					<dt><a href="#role-{r.id}">{r.titre}</a></dt>
					<dd>
						{#each r.lignes.slice(0, 5) as l, i (i)}<span>{l}</span>{/each}
						{#if r.lignes.length > 5}<span class="chaine__bref-reste">et {r.lignes.length - 5} autre{r.lignes.length - 5 > 1 ? 's' : ''}</span>{/if}
					</dd>
				</div>
			{/each}
		</dl>
	{/if}

	<ol class="chaine__fil" aria-label="Rôles dans la politique">
		{#each ROLES as [id, r] (id)}
			<li><a href="#role-{id}">{r.titre}<b>{elements(id).length}</b></a></li>
		{/each}
	</ol>

	{#each ROLES as [id, r] (id)}
		<section class="chaine__role" id="role-{id}" aria-labelledby="titre-role-{id}">
			<h3 class="chaine__titre" id="titre-role-{id}">{r.titre}<small>{r.question}</small></h3>
			{#if id === 'influence'}
				<p class="legende">
					Organisations établies dans le département qui déclarent à la HATVP des actions dans les domaines de cette politique. Le répertoire dit la
					catégorie de responsables publics visés, pas la collectivité.
				</p>
			{/if}
			{#each elements(id) as e, k (k)}
				{@const a = acteur(e.acteur)}
				{@const f = famille(e.source)}
				<article class="acteur acteur--{f ?? 'aucune'}" class:acteur--attente={e.etat === 'pas_encore'}>
					{#if a}
						<header class="acteur__tete">
							<span class="acteur__nom">
								{#if a.page?.slug}<a href={lien(a.page.type, a.page.slug)}>{a.nom}</a>{:else}{a.nom}{/if}
							</span>
							<small>{a.nature}{a.a_la_carte ? ' · à la carte' : ''}</small>
						</header>
					{/if}
					{#if e.texte}<p class="acteur__texte">{e.texte}</p>{/if}
					{#if e.personnes?.length}
						<ul class="acteur__personnes">
							{#each e.personnes as p (p.nom)}
								<li>
									<span class="acteur__initiales" aria-hidden="true">{initiales(p.nom)}</span>
									<span>
										{p.nom}<small>{p.fonction}{p.depuis ? `, depuis le ${date(p.depuis)}` : ''}</small>
										{#if p.hatvp}<small><a href={p.hatvp} rel="external noopener">Déclarations publiées par la HATVP</a></small>{/if}
									</span>
								</li>
							{/each}
						</ul>
					{/if}
					{#each e.liens ?? [] as l, i (i)}<p class="acteur__lien">{l}</p>{/each}
					{#if e.competences?.length}
						<details class="acteur__details">
							<summary>{e.competences.length} compétence{e.competences.length > 1 ? 's' : ''} de cette politique</summary>
							<ul>{#each e.competences as i (i)}<li>{definition.competences[i]}</li>{/each}</ul>
						</details>
					{/if}
					{#if e.acteurs?.length}
						<ul class="acteur__services">
							{#each e.acteurs.map(acteur).filter(Boolean) as s (s.id)}
								<li>
									<span>{s.nom}</span>
									{#if s.contact?.telephone}<a href={telephone(s.contact.telephone)}>{s.contact.telephone}</a>{/if}
									{#if s.contact?.fiche}<a href={s.contact.fiche} rel="external noopener">Fiche Service-public.fr</a>{/if}
									{#if s.contact?.entreprise}<a href={s.contact.entreprise} rel="external noopener">Annuaire des entreprises</a>{/if}
									{#if s.detail}<small class="acteur__detail">{s.nature} · {s.detail}</small>{/if}
								</li>
							{/each}
						</ul>
					{/if}
					{#if e.projets?.length}
						<ul class="acteur__projets">
							{#each e.projets as p, i (i)}
								<li><span class="num">{p.exercice}</span> · {p.dispositif} · {p.beneficiaire}<br />{p.intitule} <b class="num">{p.montant}</b></li>
							{/each}
						</ul>
						{#if e.reste}<p class="acteur__lien">Et {e.reste} autre{e.reste > 1 ? 's' : ''} projet{e.reste > 1 ? 's' : ''}.</p>{/if}
						{#if e.note}<p class="acteur__lien">{e.note}</p>{/if}
					{/if}
					{#if e.activites?.length}
						<ul class="acteur__activites">
							{#each e.activites as v, i (i)}<li><span class="num">{date(v.date)}</span> {v.objet}</li>{/each}
						</ul>
					{/if}
					{#if e.fondement}<p class="acteur__fondement">{e.fondement}</p>{/if}
					<footer class="acteur__pied">
						<span>
							<Provenance famille={f} familles={commun.familles} />
							{#if producteur(e.source)}<span class="acteur__producteur">{producteur(e.source)}{e.periode ? `, ${String(e.periode).replace('-', ' à ')}` : ''}</span>{/if}
						</span>
						<span class="acteur__actions">
							{#if peutMontrer(a)}
								<button type="button" class="acteur__carte" aria-pressed={montre(a)} onclick={() => basculer(a)}>{montre(a) ? 'Ne plus montrer' : 'Voir sur la carte'}</button>
							{/if}
						</span>
					</footer>
					{#if a?.contact && Object.keys(a.contact).length}
						<details class="acteur__contact">
							<summary>Contact institutionnel</summary>
							<dl>
								{#if a.contact.adresse}<dt>Adresse</dt><dd>{a.contact.adresse}</dd>{/if}
								{#if a.contact.telephone}<dt>Téléphone</dt><dd><a href={telephone(a.contact.telephone)}>{a.contact.telephone}</a></dd>{/if}
								{#if a.contact.courriel}<dt>Courriel</dt><dd><a href="mailto:{a.contact.courriel}">{a.contact.courriel}</a></dd>{/if}
								{#if a.contact.site}<dt>Site</dt><dd><a href={a.contact.site} rel="external noopener">{a.contact.site.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')}</a></dd>{/if}
								{#if a.contact.organigramme}<dt>Organigramme</dt><dd><a href={a.contact.organigramme} rel="external noopener">Organigramme publié</a></dd>{/if}
								{#if a.contact.fiche}<dt>Fiche</dt><dd><a href={a.contact.fiche} rel="external noopener">Annuaire de l'administration</a></dd>{/if}
							</dl>
						</details>
					{/if}
				</article>
			{:else}
				{#if !enAttente(id).length}<p class="legende">Rien dans les registres chargés pour cette rubrique.</p>{/if}
			{/each}
			{#each enAttente(id) as e, k (k)}<p class="chaine__attente">{e.texte}</p>{/each}
			{#each pieces(id) as p, i (i)}
				<article class="acteur acteur--local">
					<header class="acteur__tete"><span class="acteur__nom"><a href={p.adresse} rel="external noopener">{p.titre}</a></span><small>{commun.types_documents[p.type]?.titre}{p.date ? `, ${date(p.date)}` : ''}</small></header>
					{#each p.faits ?? [] as fait, j (j)}<p class="acteur__texte">{fait}</p>{/each}
					<footer class="acteur__pied"><span><Provenance famille="local" familles={commun.familles} /></span></footer>
				</article>
			{/each}
			{#if commun.a_verser[id]?.length}
				<p class="chaine__verser">
					<span>Pièces locales qui compléteraient :</span>
					{#each commun.a_verser[id] as k, i (k)}<abbr title="{commun.types_documents[k].apporte}. Où : {commun.types_documents[k].ou}.">{commun.types_documents[k].titre}</abbr>{i < commun.a_verser[id].length - 1 ? ' · ' : ''}{/each}
				</p>
			{/if}
		</section>
	{/each}

	<div class="chaine__provenances" aria-label="Provenance des données">
		{#each Object.entries(commun.familles) as [k, v] (k)}
			<p><Provenance famille={k} familles={commun.familles} /> {v.explication}</p>
		{/each}
	</div>
	<p class="legende">
		Compétences : registre des groupements (BANATIC) ; élus : répertoire national des élus ; contacts : annuaire de l'administration, ceux des
		institutions seulement. Ce que les registres ne disent pas (délégation d'un vice-président, opérateur d'un réseau, budget voté) se lit dans
		les pièces locales.
	</p>
</div>

<style>
	.chaine__choix {
		display: flex;
		flex-wrap: wrap;
		gap: 6px;
		margin: 0 0 10px;
	}
	.chaine__choix button {
		font: inherit;
		font-size: 12.5px;
		padding: 4px 10px;
		border: 1px solid var(--filet);
		border-radius: 999px;
		background: var(--surface);
		color: var(--encre-2);
		cursor: pointer;
	}
	.chaine__choix button[aria-pressed='true'] {
		background: var(--encre);
		border-color: var(--encre);
		color: var(--surface);
	}
	.chaine__pol {
		margin: 0 0 4px;
		font-size: 12px;
		font-weight: 700;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.chaine__bref {
		margin: 0 0 18px;
		padding: 12px 14px;
		border: 1px solid var(--filet);
		border-radius: 8px;
		background: var(--surface-sourde);
		display: grid;
		gap: 10px;
	}
	.chaine__bref > div {
		display: grid;
		grid-template-columns: 96px 1fr;
		gap: 10px;
	}
	.chaine__bref dt {
		margin: 0;
		font-size: 11.5px;
		font-weight: 700;
		letter-spacing: 0.05em;
		text-transform: uppercase;
	}
	.chaine__bref dt a {
		color: var(--encre-3);
		text-decoration: none;
	}
	.chaine__bref dd {
		margin: 0;
		display: flex;
		flex-direction: column;
		gap: 3px;
		font-size: 13.5px;
		line-height: 1.35;
	}
	.chaine__bref-reste {
		color: var(--encre-3);
		font-size: 12.5px;
	}
	.chaine__politiques {
		display: flex;
		flex-direction: column;
		gap: 4px;
		margin: 0 0 12px;
	}
	.chaine__politiques span {
		font-size: 12px;
		font-weight: 700;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--encre-3);
	}
	.chaine__politiques select {
		min-height: 40px;
		padding: 0 10px;
		border: 1px solid var(--encre-3);
		border-radius: 4px;
		background: var(--surface);
		color: var(--encre);
		font: 600 15px var(--font-sans);
	}
	.chaine__resume {
		margin: 0 0 12px;
		font-size: 16px;
		line-height: 1.45;
	}
	/* Le fil des rubriques d'une politique, de la compétence au financement. */
	.chaine__fil {
		display: grid;
		grid-template-columns: repeat(2, minmax(0, 1fr));
		gap: 4px;
		margin: 0 0 8px;
		padding: 0;
		list-style: none;
		counter-reset: role;
	}
	.chaine__fil a {
		display: flex;
		justify-content: space-between;
		gap: 6px;
		padding: 6px 8px;
		border-radius: 4px;
		background: var(--surface-sourde);
		color: var(--encre);
		font-size: 12.5px;
		font-weight: 600;
		text-decoration: none;
	}
	.chaine__fil b {
		color: var(--encre-3);
		font-variant-numeric: tabular-nums;
	}
	.chaine__attente {
		margin: 4px 0 0;
		font-size: 12.5px;
		line-height: 1.4;
		color: var(--encre-3);
	}
	.chaine__role {
		margin-top: 18px;
		scroll-margin-top: 8px;
	}
	.chaine__titre {
		display: flex;
		align-items: baseline;
		justify-content: space-between;
		gap: 8px;
		margin: 0 0 8px;
		font-size: 12px;
		font-weight: 700;
		letter-spacing: 0.06em;
		text-transform: uppercase;
		color: var(--encre-2);
	}
	.chaine__titre small {
		font-weight: 400;
		letter-spacing: 0;
		text-transform: none;
		color: var(--encre-3);
	}
	.acteur {
		margin: 0 0 8px;
		padding: 10px 12px;
		border: 1px solid var(--filet);
		border-radius: 6px;
		background: var(--surface);
	}
	/* Provenance, à la forme du cadre : pièce locale filet épais à gauche, contribution pointillée, déclaration
	   tiretée, règle de droit sans cadre ; le texte d'une statistique publique en romain à empattements. */
	.acteur--local {
		border-left: 3px solid var(--encre-2);
	}
	.acteur--contribution {
		border-style: dotted;
	}
	.acteur--declaratif {
		border-style: dashed;
	}
	.acteur--droit {
		border-color: transparent;
		background: var(--surface-sourde);
	}
	.acteur--statistique .acteur__texte {
		font-family: var(--font-serif);
	}
	.acteur--attente {
		border-style: dashed;
		background: none;
		color: var(--encre-3);
	}
	.acteur__tete {
		display: flex;
		flex-direction: column;
		margin-bottom: 4px;
	}
	.acteur__nom {
		font-weight: 700;
		line-height: 1.3;
	}
	.acteur__tete small {
		font-size: 12px;
		color: var(--encre-3);
	}
	.acteur__texte {
		margin: 0;
		font-size: 14px;
		line-height: 1.45;
	}
	.acteur__lien {
		margin: 4px 0 0;
		font-size: 12.5px;
		line-height: 1.4;
		color: var(--encre-2);
	}
	.acteur__fondement {
		margin: 6px 0 0;
		font: italic 12.5px/1.4 var(--font-serif);
		color: var(--encre-2);
	}
	.acteur__fondement::before {
		content: '§ ';
		font-style: normal;
		font-weight: 700;
	}
	.acteur__personnes {
		margin: 8px 0 0;
		padding: 0;
		list-style: none;
	}
	.acteur__personnes li {
		display: flex;
		align-items: center;
		gap: 9px;
	}
	.acteur__personnes small {
		display: block;
		font-size: 12px;
		color: var(--encre-3);
	}
	.acteur__initiales {
		flex: none;
		display: grid;
		place-items: center;
		width: 30px;
		height: 30px;
		border-radius: 50%;
		background: var(--action-fond);
		color: var(--action);
		font: 700 11.5px/1 var(--font-sans);
	}
	.acteur__details,
	.acteur__contact {
		margin-top: 6px;
		font-size: 12.5px;
	}
	.acteur__details summary,
	.acteur__contact summary {
		cursor: pointer;
		color: var(--action);
		font-weight: 600;
	}
	.acteur__details ul {
		margin: 4px 0 0;
		padding-left: 18px;
		color: var(--encre-2);
	}
	.acteur__contact dl {
		display: grid;
		grid-template-columns: 92px minmax(0, 1fr);
		gap: 2px 8px;
		margin: 6px 0 0;
	}
	.acteur__contact dt {
		color: var(--encre-3);
	}
	.acteur__contact dd {
		margin: 0;
		overflow-wrap: anywhere;
	}
	.acteur__services,
	.acteur__projets,
	.acteur__activites {
		margin: 6px 0 0;
		padding: 0;
		list-style: none;
		font-size: 12.5px;
		line-height: 1.4;
	}
	.acteur__services li,
	.acteur__projets li,
	.acteur__activites li {
		padding: 4px 0;
		border-top: 1px solid var(--filet);
	}
	.acteur__services li {
		display: flex;
		flex-wrap: wrap;
		gap: 2px 10px;
	}
	.acteur__detail {
		flex-basis: 100%;
		color: var(--encre-3);
		font-size: 12px;
	}
	.acteur__projets b {
		display: inline-block;
		margin-left: 4px;
		font-weight: 600;
	}
	.acteur__pied {
		display: flex;
		flex-wrap: wrap;
		align-items: center;
		justify-content: space-between;
		gap: 6px;
		margin-top: 8px;
		font-size: 11.5px;
		color: var(--encre-3);
	}
	.acteur__carte {
		min-height: 28px;
		padding: 2px 10px;
		border: 1px solid var(--filet);
		border-radius: 4px;
		background: var(--surface);
		color: var(--action);
		font: 600 12px var(--font-sans);
		cursor: pointer;
	}
	.acteur__carte[aria-pressed='true'] {
		border-color: var(--encre);
		color: var(--encre);
	}
	.chaine__verser {
		margin: 4px 0 0;
		font-size: 12px;
		line-height: 1.5;
		color: var(--encre-3);
	}
	.chaine__verser span {
		margin-right: 4px;
	}
	.chaine__verser abbr {
		text-decoration: underline dotted;
		cursor: help;
	}
	.chaine__provenances {
		margin-top: 22px;
		padding-top: 10px;
		border-top: 1px solid var(--filet);
		font-size: 12px;
		line-height: 1.45;
		color: var(--encre-2);
	}
	.chaine__provenances p {
		margin: 0 0 4px;
	}
</style>
