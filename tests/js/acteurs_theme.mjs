// Tableau des acteurs d'un thème (site/src/lib/acteurs-theme.js), sur un territoire fictif : lancé par
// tests/test_acteurs_theme.py avec `node`. Aucune donnée réelle : des identifiants et des noms d'essai.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const racine = process.argv[2];
const { tableauTheme, initiales, clePersonne, tranche } = await import(pathToFileURL(`${racine}/site/src/lib/acteurs-theme.js`).href);

const registre = {
	rangees: [
		{ id: 'decident', titre: 'Décident' },
		{ id: 'etat', titre: 'État' },
		{ id: 'services', titre: 'Services' },
		{ id: 'professions', titre: 'Professions' },
		{ id: 'societe', titre: 'Société' },
		{ id: 'terrain', titre: 'Terrain' }
	],
	familles: { social: 'services', etat: 'etat' },
	ignores: ['mairie'],
	cles: { cohesion: ['ccas'] }
};
const x = {
	reseau: {
		focal: 'g:1',
		relations: [
			{ de: 'c:a', vers: 'g:1', type: 'membre', politiques: [], certitude: 'registre' },
			{ de: 'c:a', vers: 'g:1', type: 'membre', politiques: [], certitude: 'deduit' },
			{ de: 'g:1', vers: 'prefecture', type: 'controle_legalite', politiques: [], certitude: 'droit' },
			{ de: 'p:1', vers: 'g:1', type: 'preside', politiques: [], certitude: 'registre' }
		],
		personnes: { 'p:1': { nom: 'Camille Dupont-Martin', fonctions: [{ acteur: 'g:1', fonction: 'Président' }] } }
	},
	acteurs: { 'g:1': { nom: 'Communauté d’essai', nature: 'Communauté de communes' }, 'c:a': { nom: 'Ville A' } },
	politiques: [
		{
			id: 'social',
			chaine: {
				competent: [
					{ acteur: 'g:1', texte: 'Action sociale d’intérêt communautaire.', source: 'S001' },
					{ acteur: 'c:a', texte: 'Action sociale communale.', source: 'S001' },
					{ acteur: 'departement', texte: 'Chef de file de l’action sociale.', source: 'droit' }
				],
				controle: [{ acteur: 'prefecture', texte: 'Contrôle de légalité des actes.', source: 'droit' }]
			},
			carte: { exercent: ['c:a'] }
		}
	]
};
const commun = {
	acteurs: { departement: { nom: 'Département d’essai' }, prefecture: { nom: 'Préfecture d’essai' } },
	influence: {},
	blasons: { mentions: { a: ['Ana Exemple', 0, 'Blason_A.svg'] }, licences: [['CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0']], page: 'https://commons.wikimedia.org/wiki/File:' }
};
const organismes = [
	{ id: 'u1', n: 'CCAS de A', k: 'ccas', c: '00001', famille: 'social', forme: 'guichet', socle: 0, ici: true },
	{ id: 'u2', n: 'CCAS de B', k: 'ccas', c: '00002', famille: 'social', forme: 'guichet', socle: 0, ici: true },
	{ id: 'u3', n: 'Mairie de A', k: 'mairie', c: '00001', famille: 'collectivite', forme: 'mairie', socle: 0, ici: true },
	{ id: 'u4', n: 'Préfecture', k: 'prefecture', c: '00001', famille: 'etat', forme: 'prefecture', socle: 2, ici: true }
];
const employeurs = [
	{ id: '1', n: 'Grand établissement', c: '00001', famille: 'employeur_prive', t: 41, a: '86.10Z' },
	{ id: '2', n: 'Petit établissement', e: 'Enseigne', c: '00001', famille: 'employeur_prive', t: 11, a: '86.10Z' }
];
const tb = tableauTheme({
	x,
	commun,
	theme: 'cohesion',
	politiques: ['social'],
	registre,
	organismes,
	types: { ccas: { mission: 'Centre communal d’action sociale : aide sociale de proximité.' }, prefecture: { mission: 'Représente l’État.' } },
	employeurs,
	medias: [],
	activites: { '86.10Z': ['Activités hospitalières', 'hopital'] },
	nomCommune: (c) => ({ '00001': 'A', '00002': 'B' })[c] ?? null
});

// La préfecture de l'annuaire et celle des chaînes ne font qu'une carte.
assert.equal([...tb.cartes.values()].filter((c) => c.id === 'prefecture').length, 1);
assert.ok(![...tb.cartes.keys()].some((k) => k === 's:u4'));
// Un type ignoré (la mairie) n'a pas de carte.
assert.ok(![...tb.cartes.keys()].includes('s:u3'));
// Acteurs clés : la commune qui exerce, le département (loi), les CCAS regroupés, le grand employeur ; dans cet ordre.
assert.deepEqual(
	tb.cles.map((c) => [c.id, c.cle]),
	[
		['c:a', 'Exerce la compétence ici'],
		['g:1', 'Exerce elle-même la compétence'],
		['departement', 'Rôle fixé par la loi'],
		['t:ccas', 'Service clé du thème, en plusieurs lieux'],
		['e:1', 'Employeur de 250 salariés et plus']
	]
);
const groupe = tb.cartes.get('t:ccas');
assert.equal(groupe.nom, 'Centre communal d’action sociale');
assert.equal(groupe.nature, '2 lieux sur le territoire');
assert.deepEqual(groupe.membres, ['s:u1', 's:u2']);
// La carte regroupée n'est pas comptée deux fois.
assert.equal(tb.total, tb.cartes.size - 1);
// Employeurs : nom du répertoire, enseigne en nature, tranche en clair ; rangés par tranche dans leur rangée.
const terrain = tb.rangees.find((r) => r.id === 'terrain').cartes.map((c) => c.id);
assert.ok(terrain.indexOf('e:1') < terrain.indexOf('e:2'));
assert.equal(tb.cartes.get('e:2').nature, 'Enseigne : Enseigne');
assert.equal(tb.cartes.get('e:2').roles[0].texte, 'Activités hospitalières · 10 à 19 salariés');
// Les personnes : initiales seulement, sans photographie.
assert.equal(tb.cartes.get('g:1').personnes[0].initiales, 'CM');
// Traits : présidence exclue, doublons fusionnés en gardant la certitude la plus faible.
const membre = tb.traits.find((t) => t.type === 'membre');
assert.equal(membre.certitude, 'deduit');
assert.equal(membre.relations.length, 2);
assert.ok(!tb.traits.some((t) => t.type === 'preside'));
// Petites fonctions.
assert.equal(initiales('Jean-Pierre Martin'), 'JM');
assert.equal(clePersonne('  Élodie   GARÇON '), 'elodie garcon');
assert.equal(tranche(null), 'effectif non publié');
assert.equal(tranche(99), 'effectif non publié');
// Blason : celui de la commune, avec auteur, licence et page ; aucun pour les autres acteurs.
assert.deepEqual(tb.cartes.get('c:a').blason, { code: 'a', auteur: 'Ana Exemple', licence: 'CC BY-SA 4.0', licenceUrl: 'https://creativecommons.org/licenses/by-sa/4.0', page: 'https://commons.wikimedia.org/wiki/File:Blason_A.svg' });
assert.equal(tb.cartes.get('g:1').blason, null);
assert.equal(tb.cartes.get('departement').blason, null);
console.log('ok');
