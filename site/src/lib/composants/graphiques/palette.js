// Couleurs catégorielles d'Atlas, dans leur ordre fixe : la couleur suit la série, jamais son rang.
// Deux couleurs passent sous 3:1 sur la surface : chaque graphique a sa légende et son tableau.
export const COULEURS = [
	'var(--donnees-cat-1)',
	'var(--donnees-cat-2)',
	'var(--donnees-cat-3)',
	'var(--donnees-cat-4)',
	'var(--donnees-cat-5)'
];

/** Au-delà de cinq catégories, les moins fournies rejoignent « Autres » ; le tableau garde tout le détail. */
export function plier(categories) {
	if (categories.length <= COULEURS.length) return categories;
	const poids = (c) => c.valeurs.reduce((a, b) => a + b, 0);
	const gardees = new Set([...categories].sort((a, b) => poids(b) - poids(a)).slice(0, COULEURS.length - 1));
	const autres = categories.filter((c) => !gardees.has(c));
	const somme = categories[0].valeurs.map((_, i) => autres.reduce((n, c) => n + c.valeurs[i], 0));
	return [...categories.filter((c) => gardees.has(c)), { libelle: 'Autres', valeurs: somme }];
}
