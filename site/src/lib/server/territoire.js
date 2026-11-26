// Ce que chaque page d'un territoire reçoit : seulement ses données, pour garder des pages légères (H2).
import { boite, unir } from '../geometrie.js';
import { evolutionEnPourcent, formaterNombre } from '../texte.js';
import { existeActeurs, lireAnalyse, lireCatalogue, lireCouches, lireCoucheUneFois, lireFiche, lireFond, lireGlossaire, lireMeta, lireQuestions, lireSerieCarte, lireSource, lireVues, listerSlugs } from './donnees.js';

const themesDisponibles = () => lireMeta().themes.filter((t) => t.disponible);

export const entreesTerritoire = (dossier) => listerSlugs(dossier).map((slug) => ({ slug }));

export const entreesThemes = (dossier) =>
	listerSlugs(dossier).flatMap((slug) => themesDisponibles().map((t) => ({ slug, theme: t.slug })));

/** En-tête commun : identité du territoire et navigation entre ses pages. */
export function coquille(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const familleDe = Object.fromEntries(lireMeta().themes.map((x) => [x.theme, x.famille]));
	return {
		territoire: {
			type: f.type,
			code: f.code,
			nom: f.nom,
			slug: f.slug,
			cartouche: f.cartouche,
			fil: f.fil,
			epci: f.epci ?? null,
			groupe: f.groupe ?? null,
			groupe_lien: f.groupe_lien ?? null,
			groupe_taille: f.groupe_taille ?? null,
			situation: f.situation ?? null,
			themes: f.themes.map(({ theme, slug: s, disponible, attention, forts }) => ({
				theme,
				slug: s,
				disponible,
				attention,
				forts,
				famille: familleDe[theme] ?? null
			}))
		}
	};
}

export function portrait(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const familleDe = Object.fromEntries(lireMeta().themes.map((x) => [x.theme, x.famille]));
	const themeDe = Object.fromEntries(f.indicateurs.map((b) => [b.id, b.theme_slug]));
	const cartes =
		f.portrait ??
		f.indicateurs.filter((b) => b.portrait).map(({ id, libelle, unite, etat, valeur_texte }) => ({ id, libelle, unite, etat, valeur_texte, ancre: true }));
	const { largeur, hauteur } = lireFond();
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		enjeux: f.enjeux ?? [],
		cartes,
		dimensions: { largeur, hauteur },
		points: f.points ?? null,
		themes: f.themes.map((x) => ({ ...x, famille: familleDe[x.theme] ?? null })),
		non_dit: f.non_dit,
		communes: f.communes ?? null,
		voisines: f.voisines ?? [],
		intercommunalites: f.intercommunalites ?? null,
		outils: f.outils ?? [],
		themeDe
	};
}

// ---------------------------------------------------------------- profil : ce qui distingue le territoire
// Couches de la carte qui disent d'un coup d'œil de quoi vit un territoire et à quoi il ressemble.
const IDENTITE = [
	{ slug: 'occupation-du-sol-dominante', libelle: 'Sol' },
	{ slug: 'premier-grand-secteur-employeur', libelle: 'Emploi salarié' },
	{ slug: 'orientation-agricole-dominante', libelle: 'Agriculture' },
	{ slug: 'densite-de-population', libelle: 'Densité' }
];
const IDENTITE_EPCI = [
	{ slug: 'part-des-terres-agricoles', libelle: 'Terres agricoles' },
	{ slug: 'part-des-forets-et-milieux-semi-naturels', libelle: 'Forêts et milieux semi-naturels' },
	{ slug: 'part-des-territoires-artificialises', libelle: 'Territoires artificialisés' }
];
const hexa = (teinte) => teinte?.split(',')[1]?.trim() ?? null;

function identite(f, presentes) {
	// Département : combien de ses communes relèvent de chaque catégorie.
	if (f.type === 'departement')
		return IDENTITE.filter((x) => presentes.has(x.slug))
			.map((x) => {
				const c = lireCoucheUneFois(x.slug);
				if (!c.categories) return null;
				const texte = c.classes.map((k) => `${k.libelle.toLowerCase()} : ${k.n} commune${k.n > 1 ? 's' : ''}`).join(' ; ');
				return { slug: x.slug, libelle: x.libelle, texte, couleur: null, categorie: true, source: c.source, periode: c.periode };
			})
			.filter(Boolean);
	const liste = f.type === 'commune' ? IDENTITE : f.type === 'epci' ? IDENTITE_EPCI : [];
	return liste
		.filter((x) => presentes.has(x.slug))
		.map((x) => {
			const c = lireCoucheUneFois(x.slug);
			const p = f.type === 'epci' ? c.epci : c;
			const v = p?.valeurs?.[f.code];
			if (!v) return null;
			const classe = 'k' in v ? p.classes[v.k] : null;
			const texte = 'k' in v ? (c.categories ? v.t : `${v.t} ${c.unite}`) : v.m;
			return { slug: x.slug, libelle: x.libelle, texte, couleur: classe ? (hexa(classe.teinte) ?? null) : null, categorie: Boolean(c.categories), source: c.source, periode: c.periode };
		})
		.filter(Boolean);
}

/** État des lieux du territoire (commune, intercommunalité) : faits de ce territoire seul, section par section, avec
 * le producteur de chaque source (RG37). Aucune comparaison avec d'autres territoires (demande de T du 17 novembre). */
function situation(f, meta) {
	return (f.etat_des_lieux ?? []).map((s) => ({
		...s,
		lignes: s.lignes.map((l) => ({ ...l, producteur: meta.sources[l.source]?.producteur ?? null }))
	}));
}

// ---------------------------------------------------------------- questions de chaque grand thème
// Registre contenus/sous-themes.yaml (proposition à valider par T) : chaque grand thème se lit question par question.
// Les constats sont composés ici par modèles (RG30), à partir des seules valeurs publiées : celle du territoire, celles
// de son intercommunalité et du département, sa position parmi les communes semblables (formulation déjà validée pour
// les enjeux) et, quand la définition de la couche le permet, une lecture. Aucun rang (RG20).
const POSITIONS = {
	'plus élevée': 'au-dessus de la moitié centrale des communes semblables',
	'plus faible': 'au-dessous de la moitié centrale des communes semblables',
	proche: 'dans la moitié centrale des communes semblables'
};
const avecUnite = (texte, unite) => (unite === '%' ? `${texte} %` : unite ? `${texte} ${unite}` : texte);
// Un nombre entier s'écrit sans décimale (« 1 procédure », jamais « 1,0 procédures ») ; sous 10, une valeur non entière
// garde une décimale. Sous 2, l'unité d'un compte passe au singulier ; « décès » est invariable.
export const chiffre = (v) => formaterNombre(v, Number.isInteger(v) || Math.abs(v) >= 10 ? 0 : 1);
const INVARIABLES = new Set(['décès']);
export const uniteAccordee = (unite, v) =>
	Number.isInteger(v) && Math.abs(v) < 2 ? unite.replace(/\p{L}+s(?=$|[^\p{L}])/gu, (m) => (INVARIABLES.has(m) ? m : m.slice(0, -1))) : unite;

function constat(slug, f, meta, reg, blocs, parFiche) {
	const m = meta.get(slug);
	const k = lireCoucheUneFois(slug);
	if (!m || !k) return null;
	const valeurDe = (v) => (!v ? null : v.t !== undefined ? (k.categories ? v.t : avecUnite(v.t, k.unite)) : (v.m ?? null));
	const ici = f.type === 'commune' ? k.valeurs?.[f.code] : f.type === 'epci' ? k.epci?.valeurs?.[f.code] : k.departement;
	const echelles = [];
	if (f.type === 'commune' && f.epci && k.epci?.valeurs?.[f.epci.code]) echelles.push({ niveau: 'epci', nom: f.epci.nom, texte: valeurDe(k.epci.valeurs[f.epci.code]) });
	if (f.type !== 'departement' && k.departement) echelles.push({ niveau: 'departement', nom: lireMeta().departement.nom, texte: valeurDe(k.departement) });
	// Position parmi les communes semblables : celle de la fiche, quand la couche reprend un indicateur comparé.
	const b = f.type === 'commune' && m.fiche ? blocs[parFiche[m.fiche]] : null;
	const position = b && !b.comparaison_masquee ? (POSITIONS[b.comparaison?.position] ?? null) : null;
	const l = reg?.lectures?.[slug];
	const v = ici?.v;
	const lecture = l && typeof v === 'number' ? (v > l.seuil ? l.dessus : v < l.seuil ? l.dessous : null)?.replaceAll('{nom}', f.nom) ?? null : null;
	// Couche publiée par commune seulement : rien à lire à l'échelle d'une intercommunalité ou du département, la carte
	// donne le détail commune par commune (le prototype ne recalcule pas ces valeurs).
	const parCommune = (f.type === 'epci' && !k.epci) || (f.type === 'departement' && !k.departement);
	return { slug, titre: m.titre, valeur: valeurDe(ici), connue: ici?.t !== undefined, parCommune, couleur: 'k' in (ici ?? {}) && k.classes?.[ici.k] ? (k.classes[ici.k].teinte?.split(',')[1]?.trim() ?? null) : null, lecture, position, echelles, source: k.source ?? m.source ?? null, periode: k.periode ?? m.periode ?? null };
}

// Évolution d'une série entre sa première et sa dernière année connues pour ce territoire ; en pourcentage pour les
// effectifs assez grands et réguliers (séries « carte » du registre des dimensions), sinon les deux valeurs seules.
function evolution(id, f) {
	const s = lireSerieCarte(id);
	const vals = s?.valeurs?.[f.code];
	if (!vals) return null;
	const connues = s.annees.map((a, i) => [a, vals[i]]).filter(([, v]) => typeof v === 'number');
	if (connues.length < 2) return null;
	const [[a0, v0], [a1, v1]] = [connues[0], connues[connues.length - 1]];
	const unite = s.unite === '€' ? ' €' : s.unite ? ` ${uniteAccordee(s.unite, v1)}` : '';
	const pct = evolutionEnPourcent(s, v0, v1);
	const ecart = pct === null ? '' : ` (${pct >= 0 ? '+' : '−'}${formaterNombre(Math.abs(pct), 1)} %)`;
	return { id, titre: s.titre, texte: `${chiffre(v1)}${unite} en ${a1}, contre ${chiffre(v0)} en ${a0}${ecart}.`, source: s.source, periode: s.periode, points: connues };
}

// Graphiques d'une question (registre contenus/sous-themes.yaml, `vues`, proposition à valider par T) : les vues
// détaillées du thème montrées dans « L'essentiel », avec leur producteur. Une vue non publiée ici est omise ; un seul
// graphique compact par question, le premier publié pour ce territoire.
function graphiquesDe(q, vues, sources) {
	return (q.vues ?? [])
		.map(({ theme, id }) => (vues?.[theme] ?? []).find((v) => v.id === id))
		.filter((v) => v && v.type !== 'etat')
		.slice(0, 1)
		.map((v) => ({ ...v, producteur: sources?.[v.source]?.producteur ?? null }));
}

function questionsDe(dimension, f, meta, reg, blocs, parFiche, vues = null, sources = null) {
	return (reg?.themes?.[dimension] ?? []).map((q) => ({
		id: q.id,
		nom: q.nom,
		question: q.question,
		couches: q.couches,
		politiques: q.politiques ?? [],
		gouvernance: Boolean(q.gouvernance),

		constats: q.couches.map((s) => constat(s, f, meta, reg, blocs, parFiche)).filter(Boolean),
		evolutions: (q.series ?? []).map((id) => evolution(id, f)).filter(Boolean),
		graphiques: graphiquesDe(q, vues, sources)
	}));
}

// ---------------------------------------------------------------- bandeau de situation
// Registre contenus/sous-themes.yaml, `jauges` (proposition à valider par T, décision 46) : une mesure clé par grand
// thème, montrée au-dessus de la carte avec la bande des communes semblables (moitié centrale, médiane) et ce qu'il faut
// pour l'expliquer au survol : la phrase publiée, la définition, le calcul, la position, les repères, la source. Les
// valeurs sont celles de la fiche, sans rien recalculer. Aucun rang (RG20), aucune couleur de jugement.
const POSITIONS_COURTES = { 'plus élevée': 'au-dessus', 'plus faible': 'au-dessous', proche: 'dans' };
// Les lignes de méthode nomment les jeux et colonnes du producteur : utiles sur la page de l'indicateur, illisibles
// dans une bulle. La ligne commune à toutes (géographie de l'année) n'explique pas la mesure.
const calculLisible = (lignes) => (lignes ?? []).filter((l) => !l.startsWith('Communes dans leurs limites')).map((l) => l.replace(/ \((?:jeu|colonne) [^)]*\)/g, ''));
const NIVEAUX_REPERES = ['epci', 'departement', 'france'];

/** Une mesure de la fiche, telle que la lisent le bandeau, la fiche ancrée et leurs infobulles : valeur, bande des
 * communes semblables, position, repères, définition, calcul et source. Null si la fiche ne la porte pas. */
function mesure(id, blocs, catalogue, glossaire) {
	const b = id ? blocs[id] : null;
	if (!b) return null;
	const e = catalogue.find((x) => x.id === id);
	const co = b.comparaison && !b.comparaison_masquee ? b.comparaison : null;
	return {
		id,
		libelle: b.libelle,
		fiche: b.fiche ?? null,
		texte: b.etat === 'valeur' ? avecUnite(b.valeur_texte, b.unite) : null,
		nombre: b.etat === 'valeur' ? (b.unite === '%' ? `${b.valeur_texte} %` : b.valeur_texte) : null,
		unite: b.unite === '%' ? '' : (b.unite ?? ''),
		etat: b.etat === 'valeur' ? null : (b.phrase_etat ?? 'Pas encore disponible.'),
		phrase: b.phrase ?? null,
		periode: b.periode ?? null,
		fiabilite: b.fiabilite_mot ?? null,
		bande: co && typeof b.valeur === 'number' ? { v: b.valeur, q1: co.q1, q3: co.q3, med: co.mediane } : null,
		position: co ? (POSITIONS_COURTES[co.position] ?? null) : null,
		positionTexte: co ? (POSITIONS[co.position] ?? null) : null,
		groupe: co ? { nom: co.groupe, taille: co.taille, chiffres: co.texte_equivalent } : null,
		// Les repères suivent la valeur, qui porte l'unité : le pourcentage seul est rappelé.
		reperes: (b.references ?? []).filter((r) => NIVEAUX_REPERES.includes(r.niveau)).map((r) => ({ nom: r.nom, texte: b.unite?.startsWith('%') ? `${r.valeur_texte} %` : r.valeur_texte })),
		definition: glossaire.get(b.libelle) ?? null,
		calcul: [e?.definition, ...calculLisible(e?.methode?.calcul)].filter(Boolean),
		source: b.source ? { id: b.source.id, producteur: b.source.producteur, nom: b.source.nom, licence: b.source.licence ?? null } : null
	};
}

function jauges(dimensions, reg, blocs, catalogue, glossaire) {
	return dimensions.map((dim) => {
		const m = mesure(reg?.jauges?.[dim.id], blocs, catalogue, glossaire);
		return { dimension: dim.id, nom: dim.nom, ...(m ?? { id: null }) };
	});
}

// Moyens de la collectivité, dans la fiche ancrée : épargne, désendettement, dépenses, aides de l'État reçues.
const MOYENS = ['FI2', 'FI3', 'FI1', 'FI5'];

/** Budget propre d'une intercommunalité ou du département (comptes de l'OFGL), dans la fiche ancrée : le dernier
 * exercice publié de chaque agrégat, en millions d'euros. Rien pour une commune : ses moyens sont ses mesures. */
export function budgetPropre(vues, meta) {
	const fin = vues?.['finances-locales'] ?? [];
	const f = fin.find((v) => v.id === 'fonctionnement' && v.structure);
	if (!f) return null;
	const dette = fin.find((v) => v.id === 'dette' && v.source === f.source);
	const dernier = (s) => [...(s?.points ?? [])].reverse().find((p) => p[1] != null) ?? null;
	const serie = (v, nom) => v?.series?.find((s) => s.nom === nom);
	const lignes = [
		['Dépenses de fonctionnement', dernier(serie(f, 'Dépenses de fonctionnement'))],
		['Épargne brute', dernier(serie(f, 'Épargne brute'))],
		['Encours de dette', dernier(serie(dette, 'Encours de dette'))]
	]
		.filter(([, p]) => p)
		.map(([libelle, p]) => ({ libelle, annee: p[0], nombre: formaterNombre(p[1] / 1e6, 1), unite: "millions d'euros" }));
	if (!lignes.length) return null;
	return { lignes, annee: Math.max(...lignes.map((l) => l.annee)), source: meta?.sources?.[f.source]?.producteur ?? null };
}

const LIEUX_PRERENDUS = 12; // la liste complète des lieux arrive avec la carte : la page reste légère (H2)

/** Familles de provenance (statistique publique, donnée administrative…) et famille de chaque producteur : la marque
 * posée à côté d'une source, sur la carte et dans le panneau. Un producteur n'appartient qu'à une famille. */
export function provenances(meta) {
	const producteurs = {};
	for (const s of Object.values(meta.sources)) if (s.famille) producteurs[s.producteur] = s.famille;
	return { familles: meta.provenances ?? {}, producteurs };
}

/** Accueil d'un territoire : sa carte, avec le panneau (situation, couches, acteurs, lieux), puis la
 * suite du portrait. Seule la géométrie du voisinage est pré-rendue : la carte s'affiche avant tout chargement ;
 * le fond complet, les couches et les lieux sont demandés ensuite. */
export function accueil(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const fond = lireFond();
	const meta = lireMeta();
	const vues = lireVues(dossier, slug);
	const parCode = new Map(fond.communes.map((c) => [c.c, c]));
	// Voisinage pré-rendu : la commune et ses voisines du département, ou les communes de l'intercommunalité.
	const codes =
		f.type === 'commune'
			? [f.code, ...(f.voisines ?? []).filter((v) => v.slug).map((v) => v.code)]
			: f.type === 'epci'
				? fond.communes.filter((c) => c.e === f.code).map((c) => c.c)
				: [];
	const voisinage = codes
		.map((c) => parCode.get(c))
		.filter(Boolean)
		.map((c) => ({ c: c.c, n: c.n, s: c.s, d: c.d, e: c.e }));
	const propres = f.type === 'commune' ? voisinage.filter((c) => c.c === f.code) : voisinage;
	const cadre = f.type === 'departement' ? [0, 0, fond.largeur, fond.hauteur] : unir(propres.map((c) => boite(c.d)));
	const autour = f.type === 'commune' ? unir(voisinage.map((c) => boite(c.d))) : cadre;
	// Valeurs du territoire pour la lecture : celles de sa fiche, avec leur période et leur source (RG37).
	const catalogue = lireCatalogue();
	const glossaire = new Map(lireGlossaire().map((g) => [g.terme, g.definition]));
	const parFiche = Object.fromEntries(catalogue.map((e) => [e.slug, e.id]));
	const blocs = Object.fromEntries(f.indicateurs.map((b) => [b.id, b]));
	const reg = lireQuestions();
	const metaCouches = new Map(lireCouches().map((c) => [c.slug, c]));
	const dimensions = lireAnalyse().dimensions.map((d) => ({
		id: d.id,
		nom: d.nom,
		question: d.question,
		questions: questionsDe(d.id, f, metaCouches, reg, blocs, parFiche, vues, meta.sources),
		// Les couches de la dimension, puis celles que ses questions ajoutent (une ligne d'une répartition, par exemple).
		couches: [...d.aplats, ...d.symboles, ...(reg?.themes?.[d.id] ?? []).flatMap((q) => q.couches).filter((s, i, a) => a.indexOf(s) === i && ![...d.aplats, ...d.symboles].some((c) => c.slug === s)).map((s) => metaCouches.get(s)).filter(Boolean)].map(({ slug: s, titre, unite, periode, fiche, mode, rapport }) => {
			// Un taux calculé pour la carte n'est pas la valeur de la fiche (un effectif) : la lecture prend celle de la couche.
			const b = rapport ? null : blocs[parFiche[fiche]];
			return {
				slug: s,
				titre,
				unite,
				periode,
				fiche,
				mode,
				ici: b ? { texte: b.valeur_texte, etat: b.etat, periode: b.periode, source: b.source?.producteur ?? null, departement: b.references?.find((r) => r.niveau === 'departement')?.valeur_texte ?? null } : null
			};
		})
	}));
	const acteurs = (vues['acteurs-et-gouvernance'] ?? [])
		.filter((v) => v.lignes?.length || v.lecture)
		.map(({ id, titre, lignes, lecture, source, notes, majorite }) => ({ id, titre, lignes: lignes ?? [], lecture, notes: notes ?? [], majorite: majorite ?? null, source: meta.sources[source]?.producteur ?? null }));
	const quartiers = (vues.demographie ?? []).some((v) => v.id === 'carte_quartiers' && v.transformation);
	const p = f.patrimoine ?? null;
	const presentes = new Set(dimensions.flatMap((m) => m.couches.map((c) => c.slug)));
	return {
		...portrait(dossier, slug),
		carte: {
			largeur: fond.largeur,
			hauteur: fond.hauteur,
			voisinage,
			cadre,
			autour,
			quartiers,
			dimensions,
			// Employeurs posés selon l'échelle (tranches SIRENE du registre des questions).
			seuils: reg?.seuils_carte ?? null,
			// Bandeau de situation : une mesure clé par grand thème.
			jauges: jauges(dimensions, reg, blocs, catalogue, glossaire),
			moyens: MOYENS.map((id) => mesure(id, blocs, catalogue, glossaire)).filter(Boolean),
			// Comptes de l'intercommunalité ou du département eux-mêmes, à côté des mesures de leurs communes.
			budget: budgetPropre(vues, meta)
		},
		acteurs,
		// Politiques lues par acteur : le fichier du territoire est demandé à l'ouverture de l'onglet.
		politiques: existeActeurs(dossier, slug) ? dossier : null,
		provenances: provenances(meta),
		profil: { identite: identite(f, presentes) },
		situation: situation(f, meta),
		patrimoine: p ? { synthese: p.synthese, sources: p.sources, lieux: (p.lieux ?? []).slice(0, LIEUX_PRERENDUS), total: p.lieux?.length ?? null } : null,
		departement: meta.departement
	};
}

export function pageTheme(dossier, slug, themeSlug) {
	const f = lireFiche(dossier, slug);
	const meta = lireMeta();
	const liste = themesDisponibles();
	const i = liste.findIndex((t) => t.slug === themeSlug);
	const methodes = Object.fromEntries(lireCatalogue().map((e) => [e.id, e.methode]));
	const blocs = f.indicateurs.filter((b) => b.theme_slug === themeSlug).map((b) => ({ ...b, methode: methodes[b.id] ?? null }));
	const ids = new Set(blocs.map((b) => b.id));
	const garder = (l) => (l ?? []).filter((p) => ids.has(p.indicateur));
	const vues = lireVues(dossier, slug)[themeSlug] ?? [];
	const utiles = new Set(vues.map((v) => v.source).filter(Boolean)); // une vue de renvoi n'a pas de source
	return {
		theme: liste[i],
		blocs,
		points: f.points ? { attention: garder(f.points.attention), forts: garder(f.points.forts) } : null,
		vues,
		sources: Object.fromEntries([...utiles].map((s) => [s, { nom: meta.sources[s].nom, producteur: meta.sources[s].producteur }])),
		cartes: lireCouches().filter((c) => c.theme === liste[i].theme).map(({ slug: s2, titre }) => ({ slug: s2, titre })),
		precedent: liste[i - 1] ?? null,
		suivant: liste[i + 1] ?? null,
		departement: meta.departement
	};
}

export function pageComparaison(dossier, slug) {
	const f = lireFiche(dossier, slug);
	return {
		blocs: f.indicateurs
			.filter((b) => b.comparaison)
			.map(({ id, libelle, unite, theme, theme_slug, valeur, valeur_texte, comparaison, source, periode }) => ({
				id,
				libelle,
				unite,
				theme,
				theme_slug,
				valeur,
				valeur_texte,
				comparaison,
				periode,
				source: source.producteur,
				source_nom: source.nom
			})),
		masques: f.indicateurs.filter((b) => b.comparaison_masquee).map((b) => b.libelle)
	};
}

/** Fiche d'une page (F-DOC-01) : seulement des textes déjà composés par modèles et les chiffres clés des thèmes,
 * avec la valeur du département en repère. Ni classement, ni points d'attention (leur affichage reste à décider),
 * ni enjeux croisés (provisoires, et trop longs pour tenir sur la page). */
export function ficheImprimable(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const parId = Object.fromEntries(f.indicateurs.map((b) => [b.id, b]));
	const themes = f.themes
		.filter((t) => t.disponible)
		.map((t) => ({
			theme: t.theme,
			lignes: (t.cartes ?? [])
				.map((c) => parId[c.id])
				.filter(Boolean)
				.map((b) => ({
					id: b.id,
					libelle: b.libelle,
					etat: b.etat,
					valeur_texte: b.valeur_texte,
					unite: b.unite,
					periode: b.periode,
					departement: b.references?.find((r) => r.niveau === 'departement')?.valeur_texte ?? null,
					producteur: b.source?.producteur ?? null
				}))
		}))
		.filter((t) => t.lignes.length);
	const producteurs = [...new Set(themes.flatMap((t) => t.lignes.map((l) => l.producteur)).filter(Boolean))].sort((a, b) =>
		a.localeCompare(b, 'fr')
	);
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		themes,
		producteurs,
		departement: lireMeta().departement.nom
	};
}

/** Ce que les documents de l'espace « Produire » partagent : repères, aides reçues, élus, sources. */
function socleDocuments(dossier, slug) {
	const f = lireFiche(dossier, slug);
	const vues = lireVues(dossier, slug);
	const meta = lireMeta();
	const vue = (theme, id) => (vues[theme] ?? []).find((v) => v.id === id) ?? null;
	const ref = (b, niveau) => b.references?.find((r) => r.niveau === niveau)?.valeur_texte ?? null;
	const indicateurs = f.indicateurs
		.filter((b) => b.etat === 'valeur' || b.etat === 'zero')
		.map((b) => ({
			id: b.id,
			theme: b.theme,
			libelle: b.libelle,
			valeur_texte: b.valeur_texte,
			unite: b.unite,
			periode: b.periode,
			phrase: b.phrase,
			departement: ref(b, 'departement'),
			france: ref(b, 'france'),
			source: b.source?.producteur ?? null,
			portrait: Boolean(b.portrait)
		}));
	const subventions = vue('finances-locales', 'subventions');
	const projets = vue('finances-locales', 'projets')?.lignes ?? [];
	const executif = vue('acteurs-et-gouvernance', f.type === 'commune' ? 'executif_communal' : 'executif_intercommunal');
	return { f, meta, vue, indicateurs, subventions, projets, executif };
}

/** Note de synthèse avant une réunion : l'essentiel en une page, avec une place pour les notes. */
export function noteReunion(dossier, slug) {
	const { f, meta, vue, indicateurs, subventions, projets, executif } = socleDocuments(dossier, slug);
	const lignes = executif?.lignes ?? [];
	const tete = lignes.find((l) => /^(maire|président)/i.test(l.libelle)) ?? null;
	const adjoints = lignes.filter((l) => /adjoint|vice-président/i.test(l.libelle)).length;
	const elus = [
		...(tete ? [tete] : []),
		...(adjoints ? [{ libelle: f.type === 'commune' ? 'Adjoints' : 'Vice-présidents', valeur_texte: String(adjoints) }] : []),
		...(vue('acteurs-et-gouvernance', 'conseillers_departementaux')?.lignes ?? []),
		...(vue('acteurs-et-gouvernance', 'parlementaires')?.lignes ?? []).filter((l) => /^Député/.test(l.libelle))
	];
	const producteurs = [
		...new Set([...indicateurs.filter((i) => i.portrait).map((i) => i.source), meta.sources[executif?.source]?.producteur, meta.sources[subventions?.source]?.producteur].filter(Boolean))
	].sort((a, b) => a.localeCompare(b, 'fr'));
	return {
		resume: f.resume,
		quiVitIci: (f.qui_vit_ici ?? []).slice(0, 3),
		reperes: indicateurs.filter((i) => i.portrait),
		elus,
		programmes: vue('acteurs-et-gouvernance', 'dispositifs')?.lignes ?? [],
		aides: subventions ? { lecture: subventions.lecture, projets: projets.slice(0, 4) } : null,
		producteurs,
		departement: meta.departement.nom
	};
}

/** Kit « dossier de subvention » (F-DOC-03) : indicateurs de contexte au choix, aides déjà reçues, sources. */
export function kitSubvention(dossier, slug) {
	const { f, meta, indicateurs, subventions, projets } = socleDocuments(dossier, slug);
	const rang = (th) => meta.themes.findIndex((x) => x.theme === th);
	return {
		resume: f.resume,
		quiVitIci: f.qui_vit_ici ?? [],
		indicateurs: [...indicateurs].sort((a, b) => rang(a.theme) - rang(b.theme)),
		aides: subventions ? { lecture: subventions.lecture, periode: subventions.periode, projets } : null,
		sourceAides: subventions ? meta.sources[subventions.source]?.producteur : null,
		departement: meta.departement.nom
	};
}

const PROJETS_AU_PLUS = 20;

/** Une vue détaillée en tableau de document : répartition, faits, grille, série (une ligne par année), empilement
 * (une ligne par période) ou liste de projets (les plus récents). */
function vueEnTableau(v, meta, nom) {
	if (!v) return null;
	const source = [meta.sources[v.source]?.producteur, v.periode].filter(Boolean).join(', ');
	const unite = v.unite ? ` (${v.unite})` : '';
	if (v.type === 'courbe' && v.annees?.length && v.series?.length) {
		const texte = (s, a) => s.points.find((p) => p[0] === a)?.[2] ?? '—';
		return {
			type: 'tableau',
			titre: `${v.titre}${unite}`,
			entetes: ['Année', ...v.series.map((s) => s.nom)],
			lignes: v.annees.map((a) => [String(a), ...v.series.map((s) => texte(s, a))]),
			source
		};
	}
	if (v.type === 'empilees' && v.periodes?.length) {
		return {
			type: 'tableau',
			titre: `${v.titre}${unite}`,
			entetes: ['Période', ...v.categories.map((c) => c.libelle), 'Total'],
			lignes: v.periodes.map((p, i) => [String(p), ...v.categories.map((c) => c.textes[i] ?? '—'), v.totaux[i] ?? '—']),
			source
		};
	}
	if (v.type === 'barres_annuelles' && v.annees?.length) {
		return {
			type: 'tableau',
			titre: `${v.titre}${unite}`,
			entetes: ['Année', ...v.details.map((d) => d.nom), v.mesure],
			lignes: v.annees.map((a, i) => [String(a), ...v.details.map((d) => d.textes[i] ?? '—'), v.textes[i] ?? '—']),
			source
		};
	}
	if (v.type === 'ecarts' && v.annees?.length && v.lignes?.length) {
		return {
			type: 'tableau',
			titre: `${v.titre}${unite}`,
			entetes: ['', ...v.annees.map((a) => `${v.moment?.entete ?? 'Fin'} ${a}`)],
			lignes: [...v.lignes.map((l) => [l.libelle, ...l.textes]), ...(v.total ? [['Ensemble', ...v.total.textes]] : [])],
			source
		};
	}
	if (v.type === 'projets' && v.lignes?.length) {
		const retenus = v.lignes.slice(0, PROJETS_AU_PLUS);
		return {
			type: 'tableau',
			titre: v.lignes.length > retenus.length ? `${v.titre} : les ${retenus.length} plus récents sur ${v.lignes.length}` : v.titre,
			entetes: ['Année', 'Projet', 'Dispositif', 'Subvention (€)', 'Coût HT (€)'],
			lignes: retenus.map((p) => [p.annee, p.intitule, p.dispositif, p.subvention_texte, p.cout_texte ?? '—']),
			source
		};
	}
	if (!v.lignes?.length) return null;
	if (v.type === 'repartition') {
		const refs = v.lignes[0]?.refs?.map((r) => r.nom) ?? [];
		const effectifs = v.lignes.some((l) => l.valeur_texte);
		return {
			type: 'tableau',
			titre: v.titre,
			entetes: ['', ...(effectifs ? ['Effectif'] : []), `${nom}${v.unite ? ` (${v.unite})` : ''}`, ...refs],
			lignes: v.lignes.map((l) => [l.libelle, ...(effectifs ? [l.valeur_texte ?? '—'] : []), l.mesure_texte ?? '—', ...(l.refs ?? []).map((r) => r.mesure_texte ?? '—')]),
			source
		};
	}
	if (v.type === 'faits') {
		return { type: 'tableau', titre: v.titre, entetes: ['Repère', 'Valeur'], lignes: v.lignes.map((l) => [l.libelle, l.valeur_texte ?? '—']), source };
	}
	if (v.type === 'grille') {
		const n = v.lignes[0]?.cellules?.length ?? 0;
		const entetes = v.entetes.length === n + 1 ? v.entetes : ['', ...v.entetes];
		return {
			type: 'tableau',
			titre: v.titre,
			entetes,
			lignes: v.lignes.map((l) => [l.precision ? `${l.libelle} (${l.precision})` : l.libelle, ...l.cellules.map((c) => c.texte ?? '—')]),
			source
		};
	}
	return null;
}

// Plan type de l'analyse des besoins sociaux (propositions/kits-documents.md) : indicateurs et vues de chaque partie.
const PLAN_ABS = [
	{ id: 'presentation', titre: 'Présentation du territoire', indicateurs: ['D01', 'D02', 'D03N', 'D03M', 'C01'], vues: [['demographie', 'populations_legales'], ['contexte-territorial', 'aire_attraction']] },
	{ id: 'familles', titre: 'Familles et enfance', indicateurs: ['D08', 'D06', 'ED1'], vues: [['demographie', 'familles'], ['education', 'ecoles']] },
	{ id: 'ages', titre: 'Personnes âgées et autonomie', indicateurs: ['D04', 'D05', 'D07'], vues: [['demographie', 'ages'], ['demographie', 'personnes_seules'], ['demographie', 'vieillissement'], ['demographie', 'ages_projetes']] },
	{ id: 'revenus', titre: 'Revenus et précarité', indicateurs: ['R01', 'R02', 'R05', 'R03', 'R03I'], vues: [['revenus-et-social', 'niveaux'], ['revenus-et-social', 'tranches_rfr']] },
	{ id: 'emploi', titre: 'Emploi et insertion', indicateurs: ['E03', 'E06', 'ED2'], vues: [['emploi-et-economie', 'activite'], ['education', 'diplomes'], ['demographie', 'categories_sociales']] },
	{ id: 'logement', titre: 'Logement', indicateurs: ['L04', 'L01V', 'L02', 'L06', 'L05'], vues: [['logement', 'statut'], ['logement', 'sru']] },
	{ id: 'services', titre: 'Santé et accès aux services', indicateurs: ['S01', 'Q01', 'M02', 'M01', 'N01'], vues: [['sante', 'autres_soignants'], ['mobilites', 'voitures']] },
	{ id: 'quartiers', titre: 'Lecture par quartier', indicateurs: [], vues: [['demographie', 'quartiers']] }
];
const A_COMPLETER_ABS = [
	{ id: 'besoins', titre: 'Besoins exprimés par les habitants et les partenaires', texte: 'enquêtes, permanences, remontées des services et des associations.' },
	{ id: 'offre', titre: "Offre d'action sociale existante et partenaires", texte: 'dispositifs du CCAS ou du CIAS, du département, de la CAF et des associations ; places et files actives.' },
	{ id: 'orientations', titre: "Enjeux et orientations retenus par le conseil d'administration", texte: 'priorités, publics, actions et calendrier.' }
];

// Plan type du rapport d'orientation budgétaire (propositions/kits-documents.md). Le prototype publie les comptes
// (OFGL), les taux votés (DGFiP) et les aides de l'État ; la loi de finances, les hypothèses et la programmation restent
// à écrire.
const PLAN_ROB = [
	{ id: 'contexte', titre: 'Contexte : population et territoire', indicateurs: ['D01', 'D02', 'C01'], vues: [['demographie', 'populations_legales'], ['demographie', 'population']] },
	{ id: 'fonctionnement', titre: 'Rétrospective : fonctionnement et épargne', indicateurs: ['FI1', 'FI2'], vues: [['finances-locales', 'fonctionnement'], ['finances-locales', 'fonctionnement_communes'], ['finances-locales', 'moyens']] },
	{ id: 'dette', titre: 'Rétrospective : dette', indicateurs: ['FI3'], vues: [['finances-locales', 'dette']] },
	{ id: 'fiscalite', titre: 'Rétrospective : taux votés', indicateurs: [], vues: [['finances-locales', 'taux_foncier_bati'], ['finances-locales', 'taux_par_collectivite'], ['finances-locales', 'taux_intercommunaux'], ['finances-locales', 'decisions_taux']] },
	{ id: 'investissement', titre: "Investissement : aides de l'État reçues", indicateurs: ['FI5'], vues: [['finances-locales', 'subventions'], ['finances-locales', 'projets']] }
];
const A_COMPLETER_ROB = [
	{ id: 'national', titre: 'Contexte national et loi de finances', texte: "concours de l'État, inflation et taux d'intérêt ; mesures de la loi de finances qui touchent la collectivité." },
	{ id: 'hypotheses', titre: 'Évolution prévisionnelle des recettes et des dépenses', texte: 'fiscalité, dotations, charges de personnel et autres charges, subventions ; hypothèses retenues.' },
	{ id: 'engagements', titre: 'Engagements pluriannuels et programmation des investissements', texte: 'opérations, autorisations de programme, financements attendus.' },
	{ id: 'gestion_dette', titre: 'Structure et gestion de la dette', texte: "prêteurs, taux, durée résiduelle, profil d'extinction ; le prototype ne publie que l'encours." },
	{ id: 'effectifs', titre: 'Structure et évolution des effectifs et des dépenses de personnel', texte: 'attendue dans les communes de plus de 10 000 habitants : effectifs, rémunérations, temps de travail.' }
];

/** Les parties d'un plan, en blocs : phrases des indicateurs (modèles, RG30), tableau des indicateurs avec leurs
 * repères, puis les vues en tableaux sourcés (RG37). Une partie sans donnée publiée est omise. */
function partiesDuPlan({ f, meta, vue, indicateurs }, plan) {
	const parId = Object.fromEntries(indicateurs.map((i) => [i.id, i]));
	const avecDepartement = f.type !== 'departement';
	return plan
		.map((p) => {
			const retenus = p.indicateurs.map((id) => parId[id]).filter(Boolean);
			const blocs = [];
			const phrases = retenus.map((i) => i.phrase).filter(Boolean);
			if (phrases.length) blocs.push({ type: 'paragraphe', texte: phrases.join(' ') });
			if (retenus.length) {
				blocs.push({
					type: 'tableau',
					titre: 'Indicateurs',
					entetes: ['Indicateur', f.nom, ...(avecDepartement ? [meta.departement.nom] : []), 'France', 'Année', 'Source'],
					lignes: retenus.map((i) => [
						i.libelle,
						`${i.valeur_texte}${i.unite ? ` ${i.unite}` : ''}`,
						...(avecDepartement ? [i.departement ?? '—'] : []),
						i.france ?? '—',
						i.periode ?? '',
						i.source ?? ''
					])
				});
			}
			for (const [theme, id] of p.vues) {
				const v = vue(theme, id);
				const t = vueEnTableau(v, meta, f.nom);
				if (!t) continue;
				if (v.lecture && !phrases.some((ph) => ph.includes(v.lecture))) blocs.push({ type: 'paragraphe', texte: v.lecture });
				blocs.push(t);
			}
			const sources = [...new Set([...retenus.map((i) => i.source), ...p.vues.map(([th, id]) => meta.sources[vue(th, id)?.source]?.producteur)].filter(Boolean))];
			return { id: p.id, titre: p.titre, blocs, sources };
		})
		.filter((p) => p.blocs.length);
}

/** Kit « analyse des besoins sociaux » (F-DOC-02) : le socle statistique, partie par partie, en blocs prêts à exporter.
 * Il assemble des phrases composées par modèles et des tableaux sourcés ; les parties qualitatives restent à écrire. */
export function kitABS(dossier, slug) {
	const socle = socleDocuments(dossier, slug);
	return { resume: socle.f.resume, parties: partiesDuPlan(socle, PLAN_ABS), aCompleter: A_COMPLETER_ABS };
}

/** Kit « rapport d'orientation budgétaire » : contexte, rétrospective des comptes, dette et aides reçues ; les
 * orientations, les hypothèses et la programmation restent à écrire par la collectivité. */
export function kitROB(dossier, slug) {
	const socle = socleDocuments(dossier, slug);
	return { resume: socle.f.resume, parties: partiesDuPlan(socle, PLAN_ROB), aCompleter: A_COMPLETER_ROB };
}

export function pageSources(dossier, slug) {
	const f = lireFiche(dossier, slug);
	// Annexe des sources (F-DOC-05) : celles des indicateurs et celles des vues détaillées, avec leur date.
	const vus = new Map();
	const entree = (id) => {
		if (!vus.has(id)) {
			const s = lireSource(id);
			vus.set(id, { id, nom: s.nom, producteur: s.producteur, licence: s.licence, acquis_le: s.acquis_le, fichiers: s.fichiers.map((x) => x.url), indicateurs: [], vues: [] });
		}
		return vus.get(id);
	};
	for (const b of f.indicateurs) entree(b.source.id).indicateurs.push(b.libelle);
	for (const liste of Object.values(lireVues(dossier, slug))) {
		for (const v of liste) if (v.source && !entree(v.source).vues.includes(v.titre)) entree(v.source).vues.push(v.titre);
	}
	return {
		resume: f.resume,
		sources: [...vus.values()].sort((a, b) => a.producteur.localeCompare(b.producteur, 'fr') || a.nom.localeCompare(b.nom, 'fr')),
		lignes: f.indicateurs.map((b) => ({
			theme: b.theme,
			libelle: b.libelle,
			valeur: b.valeur_texte,
			unite: b.unite,
			periode: b.periode,
			etat: b.etat,
			fiabilite: b.fiabilite_mot,
			source: b.source.producteur
		}))
	};
}

export { lireCatalogue };
