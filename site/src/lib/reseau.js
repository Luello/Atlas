// Réseau des acteurs d'un territoire (fenêtre « Acteurs », demande de T du 20 novembre 2026) : lecture des relations
// typées publiées par proto/reseau.py (registre contenus/reseau.yaml). Rien n'est calculé ici qui ne soit dans les
// fichiers publiés : on filtre, on regroupe, on cherche un chemin.

export const FAMILLES = ['gouvernance', 'fonctionnelle', 'hierarchique', 'controle', 'financiere', 'contractuelle', 'terrain'];

// Rôle d'un acteur vu depuis le territoire, en quelques mots (fenêtre « Qui intervient ? »).
export const ROLE_COURT = {
	membre: 'Le territoire en est membre',
	preside: 'Préside',
	rend_compte: 'Rend compte au territoire',
	exerce_pour: 'Exerce une compétence',
	competences_propres: 'Compétences propres',
	delegue: 'Délégation',
	controle_legalite: 'Contrôle de légalité',
	controle_comptes: 'Contrôle des comptes',
	comptable: 'Comptable public',
	subventionne: 'Subventionne des projets',
	percoit: 'Perçoit une ressource',
	exploite: 'Exploite un réseau',
	present: 'Présent sur le territoire'
};

// Le même rôle vu de l'autre bout du trait (l'acteur est la cible de la relation) ; absent : rien à dire de lui.
export const ROLE_SUBI = {
	subventionne: 'Reçoit des subventions de l’État',
	delegue: 'Reçoit une délégation',
	exploite: 'Exploité par un opérateur'
};

// Signe de chaque degré de certitude, posé au milieu d'un trait : la certitude ne se lit jamais à la seule couleur.
export const SIGNE_CERTITUDE = { registre: '●', droit: '§', declare: '◐', deduit: '≈', incertain: '?' };

export const GROUPES_ACTEURS = [
	['collectivites', 'Collectivités et groupements'],
	['personnes', 'Élus qui président'],
	['etat', 'État, contrôle et juridictions'],
	['services', 'Services publics et guichets'],
	['organismes', 'Organismes et établissements'],
	['operateurs', 'Réseaux et opérateurs']
];

const ETAT = new Set(['prefecture', 'crc', 'drfip', 'paierie', 'ta']);

export function groupeDe(id) {
	if (!id) return null;
	if (id.startsWith('p:')) return 'personnes';
	if (ETAT.has(id)) return 'etat';
	if (id.startsWith('s:')) return 'services';
	if (id.startsWith('u:')) return 'organismes';
	if (id.startsWith('x:')) return 'operateurs';
	return 'collectivites';
}

export function acteurDe(id, x, commun) {
	if (!id) return null;
	if (id.startsWith('p:')) {
		const p = x.reseau?.personnes?.[id];
		return p ? { id, nom: p.nom, nature: p.fonctions.map((f) => f.fonction).filter(Boolean).join(', '), hatvp: p.hatvp, personne: p } : null;
	}
	if (id.startsWith('x:')) {
		const n = x.reseau?.nommes?.[id];
		return n ? { id, ...n } : null;
	}
	return x.acteurs?.[id] ?? commun.acteurs?.[id] ?? null;
}

export const nomDe = (id, x, commun) => acteurDe(id, x, commun)?.nom ?? id;

/** Relations qui valent pour une politique : générales (sans politique) ou propres à celle-ci ; toutes sans politique. */
export function relationsPour(x, politique) {
	const rs = x.reseau?.relations ?? [];
	return politique ? rs.filter((r) => !r.politiques.length || r.politiques.includes(politique)) : rs;
}

/** Voisinage non orienté : pour chaque acteur, ses relations. */
export function voisinage(relations) {
	const v = new Map();
	for (const r of relations) {
		for (const [a, b] of [[r.de, r.vers], [r.vers, r.de]]) {
			if (!v.has(a)) v.set(a, []);
			v.get(a).push({ autre: b, r });
		}
	}
	return v;
}

// Préférence pour les maillons les plus sûrs et les plus institutionnels quand plusieurs chemins ont la même longueur.
const POIDS_FAMILLE = { gouvernance: 0, fonctionnelle: 1, controle: 2, hierarchique: 2, financiere: 3, contractuelle: 3, terrain: 4 };

/** Distances depuis `depart` (parcours en largeur), avec le maillon qui y mène. */
export function parcours(depart, relations, types) {
	const v = voisinage(relations);
	const dist = new Map([[depart, 0]]);
	const parent = new Map();
	let front = [depart];
	while (front.length) {
		const suivant = [];
		for (const a of front) {
			const liens = [...(v.get(a) ?? [])].sort(
				(p, q) => (POIDS_FAMILLE[types[p.r.type]?.famille] ?? 9) - (POIDS_FAMILLE[types[q.r.type]?.famille] ?? 9)
			);
			for (const { autre, r } of liens) {
				if (dist.has(autre)) continue;
				dist.set(autre, dist.get(a) + 1);
				parent.set(autre, { id: a, r });
				suivant.push(autre);
			}
		}
		front = suivant;
	}
	return { dist, parent };
}

/** Le chemin de `depart` à `cible` : [{ id, r }] (r : la relation qui relie l'acteur au précédent). */
export function chemin(depart, cible, relations, types) {
	const { parent } = parcours(depart, relations, types);
	if (cible === depart) return [{ id: depart, r: null }];
	if (!parent.has(cible)) return [];
	const pas = [];
	let c = cible;
	while (c !== depart) {
		const p = parent.get(c);
		pas.unshift({ id: c, r: p.r });
		c = p.id;
	}
	return [{ id: depart, r: null }, ...pas];
}

/** Résumé des cinq questions, pour la porte d'entrée de l'onglet « Acteurs » et la colonne de la fenêtre. */
export function resume(x, commun, politique) {
	const rs = relationsPour(x, politique);
	const focal = x.reseau?.focal;
	const ids = new Set(rs.flatMap((r) => [r.de, r.vers]));
	ids.delete(focal);
	const parGroupe = Object.fromEntries(GROUPES_ACTEURS.map(([g]) => [g, 0]));
	for (const id of ids) parGroupe[groupeDe(id)] += 1;
	const familles = new Set(rs.map((r) => commun.reseau?.types?.[r.type]?.famille).filter(Boolean));
	const sources = new Set(rs.map((r) => r.source).filter((s) => s !== 'droit'));
	const certitudes = {};
	for (const r of rs) certitudes[r.certitude] = (certitudes[r.certitude] ?? 0) + 1;
	const circuits = (x.reseau?.circuits ?? []).filter((c) => {
		const def = commun.reseau?.circuits?.find((d) => d.id === c.id);
		return def && (!politique || !def.politiques || def.politiques.includes(politique));
	});
	return { acteurs: ids.size, parGroupe, relations: rs.length, familles: familles.size, sources: sources.size, certitudes, circuits: circuits.length };
}

function liste(parts) {
	return parts.length > 1 ? `${parts.slice(0, -1).join(', ')} et ${parts.at(-1)}` : (parts[0] ?? '');
}

/** « 11 collectivités ou groupements, 3 élus qui président et 3 services publics » : seulement les groupes présents. */
export function phraseGroupes(parGroupe) {
	return liste(
		[
			[parGroupe.collectivites ?? 0, 'collectivité ou groupement', 'collectivités ou groupements'],
			[parGroupe.personnes ?? 0, 'élu qui préside', 'élus qui président'],
			[(parGroupe.etat ?? 0) + (parGroupe.services ?? 0), 'service public', 'services publics'],
			[(parGroupe.organismes ?? 0) + (parGroupe.operateurs ?? 0), 'organisme ou opérateur', 'organismes ou opérateurs']
		]
			.filter(([n]) => n > 0)
			.map(([n, s, p]) => pluriel(n, s, p))
	);
}

/** Ce qui n'est pas sûr, dit tel quel ; rien à signaler quand tout vient d'un registre ou de la loi. */
export function phraseCertitudes(certitudes) {
	const n = (certitudes.deduit ?? 0) + (certitudes.declare ?? 0) + (certitudes.incertain ?? 0);
	if (!n) return 'chaque relation vient d’un registre ou de la loi';
	return n > 1
		? `${pluriel(n, 'relation')} déduites, déclarées ou incertaines, signalées comme telles`
		: '1 relation déduite, déclarée ou incertaine, signalée comme telle';
}

export function pluriel(n, mot, pl) {
	return `${n.toLocaleString('fr-FR')} ${n > 1 ? (pl ?? `${mot}s`) : mot}`;
}

/** Date AAAA-MM-JJ en JJ/MM/AAAA. */
export const date = (iso) => (iso && iso.length >= 10 ? `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)}` : (iso ?? ''));
