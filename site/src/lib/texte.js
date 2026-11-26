/** Nombre à la française : espace fine insécable entre milliers, virgule décimale, vrai signe moins (comme la chaîne). */
export function formaterNombre(n, decimales = 0) {
	if (n === null || n === undefined) return '';
	return new Intl.NumberFormat('fr-FR', {
		minimumFractionDigits: decimales,
		maximumFractionDigits: decimales
	})
		.format(n)
		.replace('-', '−');
}

/** Évolution d'une série en pourcentage : seulement pour les effectifs assez grands et réguliers (séries « carte » du
 *  registre des dimensions) partis d'une valeur positive. Ailleurs les deux valeurs se lisent seules : un petit nombre
 *  double ou s'annule d'une année à l'autre, et un solde qui change de signe n'a pas de pourcentage. */
export function evolutionEnPourcent(serie, debut, fin) {
	return serie?.carte && debut > 0 ? (100 * (fin - debut)) / debut : null;
}

/** Graduation d'axe : courte et lisible, en millions au-delà du million ; vrai signe moins, comme les valeurs. */
export function formaterAxe(v) {
	const a = Math.abs(v);
	const signe = v < 0 ? '−' : '';
	if (a >= 1e6) return `${signe}${formaterNombre(a / 1e6, a % 1e6 ? 1 : 0)} M`;
	return signe + formaterNombre(a, a > 0 && a < 10 && !Number.isInteger(v) ? 1 : 0);
}

/** Graduations rondes entre min et max. */
export function graduations(min, max, n = 4) {
	const brut = (max - min || 1) / n;
	const ordre = 10 ** Math.floor(Math.log10(brut));
	const pas = [1, 2, 2.5, 5, 10].map((x) => x * ordre).find((x) => x >= brut);
	const debut = Math.floor(min / pas) * pas;
	const liste = [];
	for (let v = debut; v < max + pas * 0.999; v += pas) liste.push(Math.round(v / pas) * pas);
	return liste;
}

/** Date ISO en toutes lettres. */
export const dateLongue = (iso) =>
	iso ? new Intl.DateTimeFormat('fr-FR', { dateStyle: 'long', timeZone: 'UTC' }).format(new Date(iso)) : null;

/** Texte cité avec sa source et la date des données (RG37, F-REU-03), prêt à coller dans un document. */
export function citation({ texte, source, periode, miseAJour, territoire = null }) {
	// Le territoire est toujours nommé : une phrase qui ne le dit pas est précédée de son nom.
	let corps = texte.trim();
	if (territoire && !corps.includes(territoire)) {
		const premier = corps.split(' ')[0];
		const garder = premier.length > 1 && premier === premier.toUpperCase();
		corps = `${territoire} : ${garder ? corps : corps[0].toLowerCase() + corps.slice(1)}`;
	}
	const origine = [source?.producteur, source?.nom].filter(Boolean).join(', ');
	const annees = periode ? `, ${periode.replace('-', ' à ')}` : '';
	const date = miseAJour ? ` Données du ${dateLongue(miseAJour)}, Territoires (prototype).` : ' Territoires (prototype).';
	return `${corps} Source : ${origine}${annees}.${date}`;
}

/** Enregistre un tableau au format CSV (séparateur « ; », avec BOM pour les tableurs français). */
export function telechargerCsv(nom, entetes, lignes) {
	const cellule = (x) => `"${String(x ?? '').replace(/"/g, '""')}"`;
	const texte = [entetes, ...lignes].map((l) => l.map(cellule).join(';')).join('\r\n');
	const lien = document.createElement('a');
	lien.href = URL.createObjectURL(new Blob(['﻿' + texte], { type: 'text/csv;charset=utf-8' }));
	lien.download = nom;
	lien.click();
	URL.revokeObjectURL(lien.href);
}

/** Forme de comparaison pour la recherche : sans accents, sans casse, tirets et apostrophes en espaces,
 *  « st » et « ste » développés (Saint-Apollinaire se trouve en tapant « st apo »). */
export function normaliser(texte) {
	return String(texte)
		.normalize('NFD')
		.replace(/[̀-ͯ]/g, '')
		.toLowerCase()
		.replace(/[-'’]/g, ' ')
		.replace(/\bste\b/g, 'sainte')
		.replace(/\bst\b/g, 'saint')
		.replace(/\s+/g, ' ')
		.trim();
}
