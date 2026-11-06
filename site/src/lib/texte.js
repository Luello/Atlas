/** Nombre à la française : espace fine insécable entre milliers, virgule décimale. */
export function formaterNombre(n, decimales = 0) {
	if (n === null || n === undefined) return '';
	return new Intl.NumberFormat('fr-FR', {
		minimumFractionDigits: decimales,
		maximumFractionDigits: decimales
	}).format(n);
}

/** Graduation d'axe : courte et lisible, en millions au-delà du million. */
export function formaterAxe(v) {
	const a = Math.abs(v);
	if (a >= 1e6) return `${formaterNombre(v / 1e6, a % 1e6 ? 1 : 0)} M`;
	return formaterNombre(v, a > 0 && a < 10 && !Number.isInteger(v) ? 1 : 0);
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
