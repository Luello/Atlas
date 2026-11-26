// Acteurs d'un thème (demande de T du 20 novembre 2026, suite) : la fenêtre « Acteurs » lit le thème étudié sur la carte,
// pas une seule politique. Ce module assemble, sans rien deviner, ce que les fichiers publiés disent des acteurs d'un
// thème sur un territoire : les chaînes des politiques du thème (registre des groupements, loi), les organismes de
// l'annuaire rattachés au thème (contenus/acteurs-carte.yaml), les établissements employeurs du répertoire SIRENE, les
// opérateurs nommés par les horaires publiés, les représentants d'intérêts déclarés à la HATVP, le tissu associatif et
// les médias. Six rangées, les mêmes pour tous les thèmes, et des acteurs clés tirés de règles écrites (registre
// contenus/sous-themes.yaml, bloc `acteurs`, proposition à valider par T). Aucun classement de territoires (RG20) :
// les listes sont alphabétiques, les employeurs rangés par tranche d'effectif comme sur la carte.

import { acteurDe } from './reseau.js';

const ETAT = new Set(['prefecture', 'crc', 'drfip', 'paierie', 'ta']);
// Types de l'annuaire qui sont une institution déjà nommée par les chaînes : une seule carte pour les deux.
const ALIAS = { prefecture: 'prefecture', dr_fip: 'drfip', paierie_departementale: 'paierie', ta: 'ta' };

// Maquette de chaque institution nommée par les chaînes : forme (nature du lieu), toit (famille), socle (jusqu'où elle
// agit). Les mêmes codes que sur la carte, pour qu'un acteur se reconnaisse d'une vue à l'autre.
const AVATARS = {
	region: { famille: 'collectivite', forme: 'siege', socle: 3 },
	departement: { famille: 'collectivite', forme: 'siege', socle: 2 },
	prefecture: { famille: 'etat', forme: 'prefecture', socle: 2 },
	crc: { famille: 'justice', forme: 'justice', socle: 3 },
	ta: { famille: 'justice', forme: 'justice', socle: 2 },
	drfip: { famille: 'etat', forme: 'administration', socle: 2 },
	paierie: { famille: 'etat', forme: 'administration', socle: 1 }
};

// Échelons de l'organigramme « Comment sont-ils liés ? », de l'État au terrain.
export const ECHELONS = [
	['etat', 'L’État et ses agences'],
	['region', 'La région'],
	['departement', 'Le département'],
	['groupements', 'Intercommunalités et syndicats'],
	['communes', 'Les communes'],
	['services', 'Services publics, chambres et représentants'],
	['terrain', 'Sur le terrain']
];

// Ce que dit un trait de l'organigramme, en mots simples (le libellé complet du registre reste dans la fiche).
export const MOTS_TRAIT = {
	membre: 'membre de',
	preside: 'préside',
	rend_compte: 'rend compte',
	exerce_pour: 'exerce pour',
	competences_propres: 'compétences propres',
	delegue: 'délègue',
	controle_legalite: 'contrôle la légalité',
	controle_comptes: 'contrôle les comptes',
	comptable: 'tient les comptes',
	subventionne: 'subventionne',
	percoit: 'prélève une ressource',
	exploite: 'exploite',
	present: 'présent'
};

// Relations sans politique qui disent quelque chose de tous les thèmes : appartenance, contrôle de légalité,
// subventions, rapport annuel. Les autres (comptable, contrôle des comptes) valent pour tout acte et sont dites en légende.
const GENERALES = new Set(['membre', 'controle_legalite', 'subventionne', 'rend_compte']);
const ORDRE_CERTITUDE = ['registre', 'droit', 'declare', 'deduit', 'incertain'];

/** Les initiales d'une personne, pour sa vignette (aucune photographie d'élu local). */
export function initiales(nom) {
	const mots = String(nom ?? '').split(/[\s-]+/).filter(Boolean);
	if (!mots.length) return '?';
	return ((mots[0][0] ?? '') + (mots.length > 1 ? mots[mots.length - 1][0] : '')).toLocaleUpperCase('fr');
}

const sansAccents = (s) => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\s+/g, ' ').trim();
/** Clé de rapprochement d'une personne d'un registre à l'autre (casse et accents ignorés). */
export const clePersonne = sansAccents;

const BORNES = { 0: '0 salarié', 1: '1 ou 2 salariés', 2: '3 à 5 salariés', 3: '6 à 9 salariés', 11: '10 à 19 salariés', 12: '20 à 49 salariés', 21: '50 à 99 salariés', 22: '100 à 199 salariés', 31: '200 à 249 salariés', 32: '250 à 499 salariés', 41: '500 à 999 salariés', 42: '1 000 à 1 999 salariés', 51: '2 000 à 4 999 salariés', 52: '5 000 à 9 999 salariés', 53: '10 000 salariés et plus' };
/** Libellé d'une tranche d'effectif du répertoire SIRENE ; absente : non publiée (jamais devinée). */
export const tranche = (t) => (t === null || t === undefined ? 'effectif non publié' : (BORNES[t] ?? 'effectif non publié'));

function codeActivite(detail) {
	const m = /\((\d\d\.\d\d[A-Z])\)/.exec(detail ?? '');
	return m ? m[1] : null;
}

/**
 * Tableau des acteurs d'un thème sur un territoire.
 * @param {object} o
 * @param {object} o.x fichier d'acteurs du territoire (chaînes, réseau)
 * @param {object} o.commun fichier commun des acteurs (politiques, influence, réseau)
 * @param {string} o.theme identifiant du thème
 * @param {string[]} o.politiques politiques du thème (ou de la question choisie)
 * @param {object} o.registre bloc `acteurs` du registre des questions (rangées, familles, clés, médias)
 * @param {object[]} o.organismes organismes de l'annuaire du thème qui servent le territoire ({ id, n, k, c, famille, forme, socle, ici })
 * @param {object} o.types types de l'annuaire (mission de chacun)
 * @param {object[]|null} o.employeurs établissements employeurs du thème sur le territoire, null s'ils ne sont pas chargés
 * @param {object[]|null} o.medias établissements de presse, radio, télévision ({ ..., ici })
 * @param {object} o.activites libellé et forme de chaque activité (NAF) du fichier des employeurs
 * @param {Function} o.nomCommune nom d'une commune d'après son code
 * @param {Map} o.nuances nuance politique d'un élu, d'après la clé de son nom (listes d'élus du territoire)
 */
export function tableauTheme(o) {
	const { x, commun, theme, politiques = [], registre = {}, organismes = [], types = {}, employeurs = null, medias = null, activites = {}, nomCommune = () => null, nuances = new Map() } = o;
	const focal = x.reseau?.focal;
	const pols = new Set(politiques);
	const polsX = (x.politiques ?? []).filter((p) => pols.has(p.id));
	const relations = x.reseau?.relations ?? [];
	const familleRangee = registre.familles ?? {};
	const ignores = new Set(registre.ignores ?? []);
	const parUuid = new Map(organismes.map((og) => [og.id, og]));
	const cartes = new Map();
	// Blason d'une commune (Wikimedia Commons), avec son auteur et sa licence ; aucun pour les autres acteurs (droits
	// vérifiés : propositions/blasons-et-logos.md).
	const B = commun.blasons;
	function blasonDe(id) {
		const code = id?.startsWith('c:') ? id.slice(2) : null;
		const m = code ? B?.mentions?.[code] : null;
		if (!m) return null;
		const [licence, licenceUrl] = B.licences?.[m[1]] ?? [];
		return { code, auteur: m[0], licence, licenceUrl, page: /^https?:/.test(m[2]) ? m[2] : `${B.page}${m[2]}` };
	}

	function avatarDe(id, base = {}) {
		if (AVATARS[id]) return AVATARS[id];
		if (id.startsWith('c:')) return { famille: 'collectivite', forme: 'mairie', socle: 0 };
		if (id.startsWith('g:')) return { famille: 'collectivite', forme: 'siege', socle: 1 };
		if (id.startsWith('s:')) {
			const og = parUuid.get(id.slice(2));
			return og ? { famille: og.famille, forme: og.forme, socle: og.socle ?? 0 } : { famille: 'social', forme: 'guichet', socle: 0 };
		}
		if (id.startsWith('u:')) return { famille: 'employeur_public', forme: activites[codeActivite(base.detail)]?.[1] ?? 'bureau', socle: 0 };
		if (id.startsWith('x:reseau')) return { famille: 'transport', forme: 'gare', socle: 1 };
		if (id.startsWith('x:')) return { famille: 'transport', forme: 'entrepot', socle: 0 };
		if (id.startsWith('h:')) return { famille: 'professions', forme: 'chambre', socle: 0 };
		return { famille: 'collectivite', forme: 'bureau', socle: 0 };
	}
	function echelonDe(id, famille) {
		if (id === 'region' || id === 'departement') return id;
		if (id.startsWith('g:')) return 'groupements';
		if (id.startsWith('c:')) return 'communes';
		if (ETAT.has(id) || famille === 'etat') return 'etat';
		if (id.startsWith('s:') || id.startsWith('h:')) return 'services';
		return 'terrain';
	}
	function personnesDe(id) {
		return Object.entries(x.reseau?.personnes ?? {})
			.filter(([, p]) => p.fonctions.some((f) => f.acteur === id))
			.map(([pid, p]) => {
				const n = nuances.get(clePersonne(p.nom));
				return { id: pid, nom: p.nom, fonction: p.fonctions.find((f) => f.acteur === id)?.fonction ?? '', initiales: initiales(p.nom), hatvp: p.hatvp ?? null, couleur: n?.couleur ?? null, nuance: n?.nuance ?? null };
			});
	}
	/** Une carte par acteur ; un acteur cité par deux sources n'en a qu'une. */
	function carte(id, rangee, base = {}) {
		if (!cartes.has(id)) {
			const a = acteurDe(id, x, commun) ?? {};
			const avatar = base.avatar ?? avatarDe(id, { ...a, ...base });
			cartes.set(id, {
				id,
				nom: base.nom ?? a.nom ?? id,
				nature: base.nature ?? a.nature ?? null,
				rangee,
				echelon: base.echelon ?? echelonDe(id, avatar.famille),
				avatar,
				blason: blasonDe(id),
				roles: [],
				politiques: new Set(),
				personnes: id.startsWith('p:') ? [] : personnesDe(id),
				cle: null,
				ici: base.ici ?? true,
				lieu: base.lieu ?? null,
				type: base.type ?? null,
				detail: base.detail ?? a.detail ?? null,
				activites: base.activites ?? null,
				sources: new Set(),
				soi: id === focal,
				rang: base.rang ?? 0
			});
		}
		return cartes.get(id);
	}
	function role(c, texte, { politique = null, source = null, certitude = null, fondement = null } = {}) {
		if (source) c.sources.add(source);
		if (politique) c.politiques.add(politique);
		if (!texte) return;
		const deja = c.roles.find((r) => r.texte === texte);
		if (deja) {
			if (politique && !deja.politiques.includes(politique)) deja.politiques.push(politique);
			return;
		}
		c.roles.push({ texte, politiques: politique ? [politique] : [], source, certitude: certitude ?? (source === 'droit' ? 'droit' : 'registre'), fondement });
	}
	const certitudeExerce = (id, pol, source) => relations.find((r) => r.type === 'exerce_pour' && r.de === id && r.vers === focal && r.politiques.includes(pol))?.certitude ?? (source === 'droit' ? 'droit' : 'registre');

	// 1. Décident et exercent : les structures compétentes des politiques du thème, avec l'assemblée qui délibère.
	for (const p of polsX) {
		for (const e of p.chaine.competent ?? []) {
			if (!e.acteur) continue;
			role(carte(e.acteur, 'decident'), e.texte, { politique: p.id, source: e.source, certitude: certitudeExerce(e.acteur, p.id, e.source), fondement: e.fondement });
		}
		for (const e of p.chaine.decide ?? []) {
			if (e.acteur && cartes.has(e.acteur)) role(cartes.get(e.acteur), e.texte, { politique: p.id, source: e.source });
		}
	}

	// 2. L'État : contrôle des actes du thème, subventions, et ses services propres au thème (annuaire).
	for (const p of polsX) {
		for (const e of p.chaine.controle ?? []) {
			if (ETAT.has(e.acteur)) role(carte(e.acteur, 'etat'), e.texte, { source: e.source, fondement: e.fondement });
		}
		for (const e of p.chaine.finance ?? []) {
			if (e.projets?.length) role(carte('prefecture', 'etat'), e.texte, { politique: p.id, source: e.source, certitude: 'registre' });
		}
	}
	for (const r of relations) {
		if (r.type === 'subventionne' && ETAT.has(r.de) && !r.politiques.length && r.texte) {
			const cible = r.vers === focal ? '' : `${acteurDe(r.vers, x, commun)?.nom ?? r.vers} : `;
			role(carte(r.de, 'etat'), `${cible}${r.texte}`, { source: r.source, certitude: r.certitude });
		}
	}

	// Thème sans politique publique (institutions) : la gouvernance du territoire, d'après ses liens publiés.
	if (!polsX.length) {
		const soiLiens = x.liens?.soi;
		if (soiLiens?.acteur) role(carte(soiLiens.acteur, 'decident'), soiLiens.texte, { source: soiLiens.source });
		for (const e of x.liens?.collectivites ?? []) if (e.acteur) role(carte(e.acteur, 'decident'), e.texte, { source: e.source });
		for (const g of x.liens?.groupements ?? []) {
			if (!g.acteur) continue;
			const par = g.par?.length ? `par ${g.par.map((id) => acteurDe(id, x, commun)?.nom ?? id).join(', ')}` : 'directement';
			const sieges = g.sieges ? ` ; ${g.sieges} siège${g.sieges > 1 ? 's' : ''} au conseil` : '';
			role(carte(g.acteur, 'decident'), `Membre ${par}${sieges} ; ${g.competences} compétence${g.competences > 1 ? 's' : ''} déclarée${g.competences > 1 ? 's' : ''} au registre.`, { source: g.source, certitude: 'registre' });
		}
		for (const e of x.liens?.etat ?? []) if (ETAT.has(e.acteur)) role(carte(e.acteur, 'etat'), e.texte, { source: e.source, fondement: e.fondement });
	}

	// 3 et 4. Organismes de l'annuaire du thème, rangés par famille : services, chambres, services de l'État.
	for (const og of organismes) {
		if (ignores.has(og.k)) continue;
		const rangee = familleRangee[og.famille] ?? 'services';
		const c = carte(ALIAS[og.k] ?? `s:${og.id}`, rangee, { nom: og.n, nature: null, ici: og.ici, lieu: nomCommune(og.c), type: og.k, avatar: { famille: og.famille, forme: og.forme, socle: og.socle ?? 0 } });
		c.type = og.k;
		c.ici = og.ici;
		c.lieu = nomCommune(og.c);
		role(c, types[og.k]?.mission ?? null, { source: 'S344', certitude: 'registre' });
	}

	// Ce que les chaînes mettent en œuvre ici : services nommés, organismes publics, opérateurs, associations.
	for (const p of polsX) {
		for (const e of p.chaine.met_en_oeuvre ?? []) {
			if (e.source === 'S348') {
				const c = carte('associations', 'societe', { nom: 'Associations actives', nature: 'Répertoire national des associations', avatar: { famille: 'employeur_ess', forme: 'bureau', socle: 0 }, echelon: 'terrain' });
				role(c, e.texte.replace(/^Associations : /, ''), { source: e.source, certitude: 'registre' });
				continue;
			}
			for (const id of e.acteurs ?? []) {
				if (id.startsWith('s:')) {
					const og = parUuid.get(id.slice(2));
					const c = carte(id, og ? (familleRangee[og.famille] ?? 'services') : 'services', og ? { nom: og.n, ici: og.ici, lieu: nomCommune(og.c), type: og.k } : {});
					role(c, og ? (types[og.k]?.mission ?? null) : e.texte, { politique: p.id, source: e.source });
				} else if (id.startsWith('u:')) {
					const a = acteurDe(id, x, commun);
					role(carte(id, 'terrain', { nature: a?.nature }), a?.detail ? a.detail.charAt(0).toLocaleUpperCase('fr') + a.detail.slice(1) : null, { politique: p.id, source: e.source });
				}
			}
		}
	}
	for (const r of relations) {
		if (!r.politiques.some((p) => pols.has(p))) continue;
		if (r.type === 'exploite' || (r.type === 'present' && r.de.startsWith('x:'))) {
			role(carte(r.de, 'terrain'), r.texte, { politique: r.politiques[0], source: r.source, certitude: r.certitude });
		} else if (r.type === 'present' && r.de.startsWith('u:')) {
			const a = acteurDe(r.de, x, commun);
			role(carte(r.de, 'terrain', { nature: a?.nature }), a?.detail ? a.detail.charAt(0).toLocaleUpperCase('fr') + a.detail.slice(1) : null, { politique: r.politiques[0], source: r.source, certitude: r.certitude });
		}
	}

	// Représentants d'intérêts qui déclarent des actions sur les politiques du thème (HATVP).
	for (const p of politiques) {
		for (const e of commun.influence?.[p] ?? []) {
			const c = carte(e.acteur, 'professions', { echelon: 'services' });
			role(c, e.texte, { politique: p, source: e.source, certitude: 'declare' });
			c.activites = [...(c.activites ?? []), ...(e.activites ?? [])].slice(0, 4);
		}
	}

	// 5. Établissements employeurs du thème (déjà rangés par tranche, puis par nom).
	for (const em of employeurs ?? []) {
		const act = activites[em.a];
		const c = carte(`e:${em.id}`, 'terrain', {
			nom: em.n,
			nature: em.e && em.e !== em.n ? `Enseigne : ${em.e}` : null,
			lieu: nomCommune(em.c),
			avatar: { famille: em.famille, forme: act?.[1] ?? 'bureau', socle: 0 },
			echelon: 'terrain',
			rang: em.t ?? -1
		});
		c.tranche = em.t ?? null;
		role(c, [act?.[0], tranche(em.t)].filter(Boolean).join(' · '), { source: 'S347', certitude: 'registre' });
	}

	// 6. Médias : presse, radio, télévision du territoire, et les plus grands du département.
	for (const m of medias ?? []) {
		const act = activites[m.a];
		const c = carte(`m:${m.id}`, 'societe', {
			nom: m.e ?? m.n,
			nature: m.e ? m.n : null,
			lieu: nomCommune(m.c),
			ici: m.ici,
			avatar: { famille: m.famille, forme: 'media', socle: m.ici ? 0 : 2 },
			echelon: 'terrain',
			rang: m.t ?? -1
		});
		role(c, [act?.[0], m.t ? tranche(m.t) : null].filter(Boolean).join(' · '), { source: 'S347', certitude: 'registre' });
	}

	// Acteurs clés : des règles écrites, dans cet ordre, sans classement.
	const cles = [];
	const marquer = (id, pourquoi) => {
		const c = cartes.get(id);
		if (c && !c.cle) {
			c.cle = pourquoi;
			cles.push(c);
		}
	};
	const exercent = [...new Set(polsX.flatMap((p) => p.carte?.exercent ?? p.carte?.pivots ?? []))];
	const autresExercent = Math.max(0, exercent.length - 3);
	for (const id of exercent.slice(0, 3)) marquer(id, id === focal ? 'Exerce elle-même la compétence' : 'Exerce la compétence ici');
	for (const p of polsX) for (const e of p.chaine.competent ?? []) if (e.acteur === focal) marquer(focal, 'Exerce elle-même la compétence');
	for (const p of polsX) {
		for (const e of p.chaine.competent ?? []) if ((e.acteur === 'region' || e.acteur === 'departement') && e.source === 'droit') marquer(e.acteur, 'Rôle fixé par la loi');
	}
	const tri = new Intl.Collator('fr');
	// Un type clé présent en plusieurs lieux sur le territoire (les CCAS d'une intercommunalité) : une carte qui les
	// regroupe, plutôt qu'un lieu choisi au hasard de l'ordre alphabétique.
	const regroupes = [];
	for (const k of registre.cles?.[theme] ?? []) {
		const memes = [...cartes.values()].filter((y) => y.type === k).sort((a, b) => Number(b.ici) - Number(a.ici) || tri.compare(a.nom, b.nom));
		const ici = memes.filter((y) => y.ici);
		if (ici.length > 1) {
			const mission = types[k]?.mission ?? '';
			const libelle = (mission.includes(' : ') ? mission.split(' : ')[0] : mission.replace(/\.$/, '')) || ici[0].nom;
			const g = {
				...ici[0],
				id: `t:${k}`,
				nom: libelle,
				nature: `${ici.length} lieux sur le territoire`,
				rangee: null,
				echelon: null,
				lieu: null,
				personnes: [],
				membres: ici.map((y) => y.id),
				roles: ici[0].roles.slice(0, 1),
				cle: null,
				sources: new Set(['S344'])
			};
			cartes.set(g.id, g);
			regroupes.push(g.id);
			marquer(g.id, 'Service clé du thème, en plusieurs lieux');
		} else if (memes[0]) marquer(memes[0].id, memes[0].ici ? 'Service clé du thème, sur place' : 'Service clé du thème, compétent ici');
	}
	const emp = [...cartes.values()].filter((c) => c.id.startsWith('e:'));
	let grands = emp.filter((c) => (c.tranche ?? 0) >= 32);
	if (!grands.length) {
		const haut = Math.max(-1, ...emp.map((c) => c.tranche ?? -1));
		if (haut >= 21) grands = emp.filter((c) => c.tranche === haut);
	}
	for (const c of grands.slice(0, 3)) marquer(c.id, (c.tranche ?? 0) >= 32 ? 'Employeur de 250 salariés et plus' : `Employeur de la tranche la plus haute ici (${tranche(c.tranche)})`);

	// Rôles d'une carte : ceux de la première politique du thème d'abord (celle de la question lue).
	const rangPol = (r) => (r.politiques.length ? Math.min(...r.politiques.map((p) => politiques.indexOf(p))) : politiques.length);
	for (const c of cartes.values()) c.roles.sort((a, b) => rangPol(a) - rangPol(b));

	// Rangées : acteurs clés d'abord, puis ceux qui sont sur place, puis par nom ; employeurs et médias par tranche.
	const ordre = (a, b) => Number(Boolean(b.cle)) - Number(Boolean(a.cle)) || Number(b.ici) - Number(a.ici) || b.rang - a.rang || tri.compare(a.nom, b.nom);
	const rangees = (registre.rangees ?? []).map((r) => ({ ...r, cartes: [...cartes.values()].filter((c) => c.rangee === r.id).sort(ordre) }));

	// Organigramme : le territoire et les traits que les sources montrent entre les acteurs du thème.
	const a0 = acteurDe(focal, x, commun) ?? {};
	const soi = cartes.get(focal) ?? {
		id: focal, nom: a0.nom ?? focal, nature: a0.nature ?? null, rangee: null, echelon: echelonDe(focal, 'collectivite'), avatar: avatarDe(focal), blason: blasonDe(focal), roles: [], politiques: new Set(), personnes: personnesDe(focal), cle: null, ici: true, soi: true, sources: new Set(), rang: 0
	};
	const traits = new Map();
	for (const r of relations) {
		if (r.type === 'preside' || r.type === 'present') continue;
		const dedans = (id) => id === focal || cartes.has(id);
		if (!dedans(r.de) || !dedans(r.vers)) continue;
		if (r.politiques.length ? !r.politiques.some((p) => pols.has(p)) : !GENERALES.has(r.type)) continue;
		const k = `${r.de}|${r.vers}|${r.type}`;
		const avant = traits.get(k);
		if (!avant) traits.set(k, { de: r.de, vers: r.vers, type: r.type, mots: MOTS_TRAIT[r.type] ?? r.type, certitude: r.certitude, relations: [r] });
		else {
			avant.relations.push(r);
			if (ORDRE_CERTITUDE.indexOf(r.certitude) > ORDRE_CERTITUDE.indexOf(avant.certitude)) avant.certitude = r.certitude;
		}
	}

	return { cles, autresExercent, rangees, soi, traits: [...traits.values()], cartes, total: cartes.size - regroupes.length };
}
