// « Dans le temps » : un nombre entier s'écrit sans décimale et, sous 2, avec son unité au singulier (« 1 procédure en
// 2025 », jamais « 1,0 procédures ») ; une valeur non entière sous 10 garde sa décimale.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const racine = process.argv[2] ?? '.';
process.env.PROTO_SITE = `${racine}/donnees/sorties/site`;
const { chiffre, uniteAccordee } = await import(pathToFileURL(`${racine}/site/src/lib/server/territoire.js`).href);
const espaces = (t) => t.replace(/\s/g, ' ');

assert.equal(chiffre(1), '1');
assert.equal(chiffre(0), '0');
assert.equal(chiffre(4.5), '4,5');
assert.equal(chiffre(-0.92), '−0,9');
assert.equal(espaces(chiffre(14138)), '14 138');
assert.equal(uniteAccordee('procédures', 1), 'procédure');
assert.equal(uniteAccordee('procédures', 0), 'procédure');
assert.equal(uniteAccordee('procédures', 2), 'procédures');
assert.equal(uniteAccordee('établissements', 1), 'établissement');
assert.equal(uniteAccordee('décès', 1), 'décès');
assert.equal(uniteAccordee('habitants par km²', 1), 'habitant par km²');
assert.equal(uniteAccordee('logements', 1.5), 'logements');
assert.equal(uniteAccordee('%', 1), '%');
console.log('ok');
