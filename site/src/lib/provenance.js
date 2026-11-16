// Provenance d'une donnée (contenus/provenances.yaml, demande de T du 16 novembre) : statistique publique, donnée
// administrative, déclaration, document local, contribution libre, règle de droit. Une marque typographique, la même
// partout (styles dans site.css) : la famille se repère d'un coup d'œil sans ajouter de couleur.
export const COURTS = {
	statistique: 'Stat. publique',
	administratif: 'Registre',
	declaratif: 'Déclaration',
	local: 'Document local',
	contribution: 'Contribution libre',
	droit: 'Droit'
};

/** Famille d'une source désignée par son producteur (un producteur n'appartient qu'à une famille). Une couche calculée
 * cite plusieurs producteurs à la suite (« INSEE, DGCL ; … ; Cerema ») : le premier cité, celui de la mesure, compte. */
export function familleDe(provenances, producteur) {
	const p = provenances?.producteurs;
	if (!p || !producteur) return null;
	if (p[producteur]) return p[producteur];
	const debut = Object.keys(p)
		.filter((k) => producteur.startsWith(`${k} ;`) || producteur.startsWith(`${k},`))
		.sort((a, b) => b.length - a.length)[0];
	return debut ? p[debut] : null;
}

/** Bulle d'aide : le libellé de la famille et ce qu'il veut dire. */
export function explication(familles, famille) {
	const f = familles?.[famille];
	return f ? `${f.libelle} : ${f.explication}` : null;
}
