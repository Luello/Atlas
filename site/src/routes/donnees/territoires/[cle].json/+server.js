import { json } from '@sveltejs/kit';
import { lireFiche, listerSlugs } from '#lib/server/donnees.js';

// Indicateurs d'un territoire sous forme compacte, demandés à la volée par la page « Comparer » (F-CMP-04).
// Clé : « commune-<slug> », « epci-<slug> » ou « departement-<slug> ».
export const prerender = true;
const DOSSIERS = { commune: 'communes', epci: 'intercommunalites', departement: 'departements' };

export const entries = () =>
	Object.entries(DOSSIERS).flatMap(([type, dossier]) => listerSlugs(dossier).map((slug) => ({ cle: `${type}-${slug}` })));

export function GET({ params }) {
	const i = params.cle.indexOf('-');
	const type = params.cle.slice(0, i);
	const f = lireFiche(DOSSIERS[type], params.cle.slice(i + 1));
	return json({
		type: f.type,
		code: f.code,
		nom: f.nom,
		slug: f.slug,
		mise_a_jour: f.cartouche?.mise_a_jour ?? null,
		indicateurs: f.indicateurs.map((b) => ({
			id: b.id,
			theme: b.theme,
			libelle: b.libelle,
			unite: b.unite,
			etat: b.etat,
			valeur_texte: b.valeur_texte,
			periode: b.periode,
			source: b.source?.producteur ?? null
		}))
	});
}
