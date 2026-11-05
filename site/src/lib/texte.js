/** Nombre à la française : espace fine insécable entre milliers, virgule décimale. */
export function formaterNombre(n, decimales = 0) {
	if (n === null || n === undefined) return '';
	return new Intl.NumberFormat('fr-FR', {
		minimumFractionDigits: decimales,
		maximumFractionDigits: decimales
	}).format(n);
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
