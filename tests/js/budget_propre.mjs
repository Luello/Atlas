// Budget propre d'une intercommunalité ou du département dans la fiche ancrée (comptes de l'OFGL, S369 et S370) :
// dernier exercice publié de chaque agrégat, en millions d'euros ; rien pour une commune ou sans comptes propres.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const racine = process.argv[2] ?? '.';
process.env.PROTO_SITE = `${racine}/donnees/sorties/site`;
const { budgetPropre } = await import(pathToFileURL(`${racine}/site/src/lib/server/territoire.js`).href);

const fonctionnement = {
	id: 'fonctionnement',
	structure: 'epci',
	source: 'S369',
	series: [
		{ nom: 'Dépenses de fonctionnement', points: [[2024, 100_000_000, ''], [2025, 112_340_000, '']] },
		{ nom: 'Recettes de fonctionnement', points: [[2024, 120_000_000, ''], [2025, 130_000_000, '']] },
		{ nom: 'Épargne brute', points: [[2024, 20_000_000, ''], [2025, null, '']] }
	]
};
const dette = { id: 'dette', source: 'S369', series: [{ nom: 'Encours de dette', points: [[2025, 45_000_000, '']] }] };
const meta = { sources: { S369: { producteur: 'OFGL, DGCL, DGFiP' } } };

const b = budgetPropre({ 'finances-locales': [fonctionnement, dette] }, meta);
assert.deepEqual(
	b.lignes.map((l) => [l.libelle, l.annee, l.nombre.replace(/\s/g, ' ')]),
	[
		['Dépenses de fonctionnement', 2025, '112,3'],
		['Épargne brute', 2024, '20,0'],
		['Encours de dette', 2025, '45,0']
	]
);
assert.equal(b.annee, 2025);
assert.equal(b.source, 'OFGL, DGCL, DGFiP');
// Une commune, ou une intercommunalité dont seuls les budgets des communes sont connus : rien.
assert.equal(budgetPropre({ 'finances-locales': [{ ...fonctionnement, structure: undefined }] }, meta), null);
assert.equal(budgetPropre({}, meta), null);
// Une dette d'une autre source (somme des communes) n'est pas prise pour celle de la structure.
const b2 = budgetPropre({ 'finances-locales': [fonctionnement, { ...dette, source: 'S151' }] }, meta);
assert.deepEqual(b2.lignes.map((l) => l.libelle), ['Dépenses de fonctionnement', 'Épargne brute']);
console.log('ok');
