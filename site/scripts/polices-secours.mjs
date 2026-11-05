// Polices de secours ajustées (méthode Capsize) : la police système reçoit les métriques de la police web
// (size-adjust, ascent-override, descent-override, line-gap-override). Quand Source Sans 3 et Source Serif 4
// arrivent, le texte ne se réagence pas : pas de décalage de mise en page (CLS, critère H2).
// Régénérer : npm run polices
import { createFontStack } from '@capsizecss/core';
import arial from '@capsizecss/metrics/arial';
import sourceSans3 from '@capsizecss/metrics/sourceSans3';
import sourceSerif4 from '@capsizecss/metrics/sourceSerif4';
import timesNewRoman from '@capsizecss/metrics/timesNewRoman';
import { writeFileSync } from 'node:fs';

// Liberation Sans et Arimo ont les métriques d'Arial ; Liberation Serif et Tinos celles de Times New Roman.
const AJOUTS = {
	"local('ArialMT')": "local('ArialMT'), local('Liberation Sans'), local('Arimo')",
	"local('TimesNewRomanPSMT')": "local('TimesNewRomanPSMT'), local('Liberation Serif'), local('Tinos')"
};

const blocs = [];
for (const [web, secours] of [
	[sourceSans3, arial],
	[sourceSerif4, timesNewRoman]
]) {
	const { fontFaces } = createFontStack([web, secours], { fontFaceFormat: 'styleString' });
	blocs.push(Object.entries(AJOUTS).reduce((css, [avant, apres]) => css.replace(avant, apres), fontFaces));
}
const entete = '/* Généré par scripts/polices-secours.mjs — ne pas modifier à la main. */\n';
writeFileSync('src/lib/polices-secours.css', entete + blocs.join('\n') + '\n');
console.log(entete + blocs.join('\n'));
