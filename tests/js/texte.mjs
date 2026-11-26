// Nombres des axes : vrai signe moins (U+2212), comme les valeurs mises en forme par la chaîne, jamais un trait d'union.
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const racine = process.argv[2] ?? '.';
const { evolutionEnPourcent, formaterAxe, formaterNombre, graduations } = await import(pathToFileURL(`${racine}/site/src/lib/texte.js`).href);

assert.equal(formaterAxe(-80), '−80');
assert.equal(formaterAxe(0), '0');
assert.equal(formaterAxe(-0), '0');
assert.equal(formaterAxe(20), '20');
assert.equal(formaterAxe(-2.5), '−2,5');
assert.equal(formaterAxe(-1_500_000), '−1,5 M');
assert.ok(!graduations(-1050, 1598).map(formaterAxe).join(' ').includes('-'));

assert.equal(formaterNombre(-71), '−71');
assert.equal(formaterNombre(-2.25, 1), '−2,3');
assert.equal(formaterNombre(1050).replace(/\s/g, ' '), '1 050');

// Pourcentage réservé aux effectifs assez grands et réguliers, partis d'une valeur positive.
assert.equal(evolutionEnPourcent({ carte: true }, 200, 150), -25);
assert.equal(evolutionEnPourcent({ carte: false }, 2, 1), null);
assert.equal(evolutionEnPourcent({ carte: true }, -21, -71), null);
assert.equal(evolutionEnPourcent({ carte: true }, 0, 5), null);
assert.equal(evolutionEnPourcent(undefined, 2, 1), null);
console.log('ok');
