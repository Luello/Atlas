// Maquettes isométriques des lieux clés, dessinées en SVG, sans image ni bibliothèque : quelques centaines d'octets.
// Une maquette dit le type d'édifice que nomme la notice (église, château, abbaye…), jamais son architecture réelle :
// c'est un pictogramme en volume, pas une reconstitution. Le sol est en (0, 0) ; une unité vaut environ un pixel à
// l'échelle 1. Les faces portent des classes : les couleurs viennent des jetons du système de design.

const C = Math.cos(Math.PI / 6);
const iso = (x, y, z) => [(x - y) * C, (x + y) * 0.5 - z];
const pt = (p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`;
const poly = (...ps) => `M${ps.map((p) => pt(iso(...p))).join('L')}Z`;

/** Pavé : faces gauche (y = y0 + d), droite (x = x0 + w) et dessus. */
function pave(x0, y0, w, d, h, z0 = 0) {
	const z = z0 + h;
	return [
		['g', poly([x0, y0 + d, z0], [x0 + w, y0 + d, z0], [x0 + w, y0 + d, z], [x0, y0 + d, z])],
		['d', poly([x0 + w, y0, z0], [x0 + w, y0 + d, z0], [x0 + w, y0 + d, z], [x0 + w, y0, z])],
		['h', poly([x0, y0, z], [x0 + w, y0, z], [x0 + w, y0 + d, z], [x0, y0 + d, z])]
	];
}

/** Toit à deux pans, faîtage parallèle à x : pan avant, pignon droit. */
function toitX(x0, y0, w, d, h, r) {
	const m = y0 + d / 2;
	return [
		['t2', poly([x0, y0, h], [x0 + w, y0, h], [x0 + w, m, h + r], [x0, m, h + r])],
		['t', poly([x0, y0 + d, h], [x0 + w, y0 + d, h], [x0 + w, m, h + r], [x0, m, h + r])],
		['d', poly([x0 + w, y0, h], [x0 + w, y0 + d, h], [x0 + w, m, h + r])]
	];
}

/** Toit à deux pans, faîtage parallèle à y : pan droit, pignon avant. */
function toitY(x0, y0, w, d, h, r) {
	const m = x0 + w / 2;
	return [
		['t2', poly([x0, y0, h], [x0, y0 + d, h], [m, y0 + d, h + r], [m, y0, h + r])],
		['t', poly([x0 + w, y0, h], [x0 + w, y0 + d, h], [m, y0 + d, h + r], [m, y0, h + r])],
		['g', poly([x0, y0 + d, h], [x0 + w, y0 + d, h], [m, y0 + d, h + r])]
	];
}

/** Toit en pyramide (flèche, pavillon). */
function pyramide(x0, y0, w, d, h, r) {
	const s = [x0 + w / 2, y0 + d / 2, h + r];
	return [
		['t2', poly([x0, y0 + d, h], [x0 + w, y0 + d, h], s)],
		['t', poly([x0 + w, y0, h], [x0 + w, y0 + d, h], s)]
	];
}

/** Tour ronde coiffée d'un cône. */
function tour(cx, cy, r, h, cone, z0 = 0) {
	const rx = r * C * Math.SQRT2;
	const ry = r * 0.5 * Math.SQRT2;
	const [bx, by] = iso(cx, cy, z0);
	const [, hy] = iso(cx, cy, z0 + h);
	const f = (n) => n.toFixed(1);
	const corps = `M${f(bx - rx)} ${f(hy)}L${f(bx - rx)} ${f(by)}A${f(rx)} ${f(ry)} 0 0 0 ${f(bx + rx)} ${f(by)}L${f(bx + rx)} ${f(hy)}Z`;
	const morceaux = [['g', corps], ['h', `M${f(bx - rx)} ${f(hy)}A${f(rx)} ${f(ry)} 0 1 0 ${f(bx + rx)} ${f(hy)}A${f(rx)} ${f(ry)} 0 1 0 ${f(bx - rx)} ${f(hy)}Z`]];
	if (cone) morceaux.push(['t', `M${f(bx - rx * 1.12)} ${f(hy)}L${f(bx)} ${f(hy - cone)}L${f(bx + rx * 1.12)} ${f(hy)}A${f(rx * 1.12)} ${f(ry * 1.12)} 0 0 1 ${f(bx - rx * 1.12)} ${f(hy)}Z`]);
	return morceaux;
}

/** Ouverture sombre (porte, arche) sur la face gauche d'un pavé. */
function baie(x0, y0, w, h) {
	return [['o', poly([x0, y0, 0], [x0 + w, y0, 0], [x0 + w, y0, h], [x0, y0, h])]];
}

const MODELES = {
	eglise: [...pave(0, 0, 11, 4.5, 4.5), ...toitX(0, 0, 11, 4.5, 4.5, 3.2), ...pave(8, 0.5, 3.6, 3.6, 10), ...pyramide(8, 0.5, 3.6, 3.6, 10, 6), ...baie(9, 4.1, 1.4, 2.6)],
	chateau: [
		...tour(0.5, 0.5, 1.9, 8.5, 4.5),
		...pave(0, 0, 10, 6, 6),
		...toitX(0, 0, 10, 6, 6, 3.5),
		...tour(10, 6, 2, 9, 5),
		...tour(0, 6, 1.8, 8, 4.5),
		...tour(10, 0, 1.8, 8, 4.5)
	],
	abbaye: [
		...pave(0, 0, 3.5, 11, 4),
		...toitY(0, 0, 3.5, 11, 4, 2.5),
		...pave(0, 0, 12, 4, 5.5),
		...toitX(0, 0, 12, 4, 5.5, 3.4),
		...pave(9, 0.4, 3, 3, 9.5),
		...pyramide(9, 0.4, 3, 3, 9.5, 3),
		...pave(3.5, 8, 8.5, 3, 3.5),
		...toitX(3.5, 8, 8.5, 3, 3.5, 2)
	],
	palais: [
		...pave(0, 0, 14, 5, 6),
		...toitX(0, 0, 14, 5, 6, 2.6),
		...pave(5, -0.4, 4.2, 5.8, 8),
		...pyramide(5, -0.4, 4.2, 5.8, 8, 3),
		...pave(11, 0.8, 2.6, 2.6, 12),
		...pyramide(11, 0.8, 2.6, 2.6, 12, 4)
	],
	hopital: [...pave(0, 0, 13, 4.5, 4), ...toitX(0, 0, 13, 4.5, 4, 5), ...pave(0, 4.5, 4, 5, 4), ...toitY(0, 4.5, 4, 5, 4, 4)],
	fort: [
		...pave(0, 0, 9, 9, 4.5),
		...pave(-0.8, -0.8, 2.6, 2.6, 7),
		...pave(7.2, -0.8, 2.6, 2.6, 7),
		...pave(-0.8, 7.2, 2.6, 2.6, 7),
		...pave(7.2, 7.2, 2.6, 2.6, 7),
		...baie(3.5, 9, 2, 3)
	],
	porte: [...pave(0, 0, 3.2, 3.2, 9), ...pyramide(0, 0, 3.2, 3.2, 9, 3), ...pave(3.2, 0.3, 3.6, 2.6, 6), ...pave(6.8, 0, 3.2, 3.2, 9), ...pyramide(6.8, 0, 3.2, 3.2, 9, 3), ...baie(3.9, 2.9, 2.2, 3.8)],
	pont: [...pave(0, 0, 13, 2.6, 2.4), ...baie(1.5, 2.6, 3, 1.6), ...baie(5, 2.6, 3, 1.6), ...baie(8.5, 2.6, 3, 1.6)],
	halle: [...pave(0.5, 0.5, 9, 6, 2), ...toitX(-0.5, -0.5, 11, 8, 2, 4.2)],
	prehistoire: [['g', poly([0, 1.2, 0], [1.8, 1.2, 0], [1.4, 1.1, 6.5], [0.3, 1.1, 7])], ['d', poly([1.8, 0, 0], [1.8, 1.2, 0], [1.4, 1.1, 6.5], [1.5, 0.1, 6.2])]],
	site: [...pave(0, 0, 8, 1.2, 2.5), ...pave(0, 0, 1.2, 7, 1.8), ...pave(5, 4, 4, 1.2, 1.4), ...pave(8, 0, 1.2, 4, 3.2)],
	croix: [...pave(0, 0, 2.4, 2.4, 1.2), ...pave(0.85, 0.85, 0.7, 0.7, 8.5, 1.2), ...pave(-0.6, 0.85, 3.6, 0.7, 0.7, 6.8)],
	demeure: [...pave(0, 0, 7, 5, 4.2), ...toitX(0, 0, 7, 5, 4.2, 3.2)],
	musee: [
		...pave(0, 0, 11, 7, 5),
		['h', poly([0, 0, 5], [11, 0, 5], [11, 7, 5], [0, 7, 5])],
		['t', poly([0, 7, 5], [11, 7, 5], [5.5, 7, 7.6])],
		...[1, 3.2, 5.4, 7.6, 9.8].map((x) => ['o', poly([x, 7.05, 0.4], [x + 0.6, 7.05, 0.4], [x + 0.6, 7.05, 4.6], [x, 7.05, 4.6])])
	]
};

// Recentrage : chaque maquette posée sur son point, le pied au point, centrée en largeur. Seuls les sommets des
// polygones comptent (les arcs des tours débordent à peine).
function recentrer(morceaux) {
	const sommets = morceaux.flatMap(([, d]) => [...d.matchAll(/[ML](-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)/g)].map((m) => [Number(m[1]), Number(m[2])]));
	const xs = sommets.map((p) => p[0]);
	const ys = sommets.map((p) => p[1]);
	const x0 = Math.min(...xs);
	const x1 = Math.max(...xs);
	const bas = Math.max(...ys);
	return { morceaux, largeur: x1 - x0, hauteur: bas - Math.min(...ys), dx: -(x0 + x1) / 2, dy: -bas };
}

export const MAQUETTES = Object.fromEntries(Object.entries(MODELES).map(([k, v]) => [k, recentrer(v)]));

// ---------------------------------------------------------------- acteurs (registre contenus/acteurs-carte.yaml)
// Une forme par nature de lieu (hôtel de ville, guichet, usine, gare…) ; le toit, plat ou en pente, porte la couleur
// de la famille (collectivité, État, protection sociale, employeur…) ; les murs sont clairs et froids, pour ne pas se
// confondre avec la pierre des monuments. Comme pour le patrimoine : un pictogramme, jamais le bâtiment réel.

/** Pavé à toit plat : le dessus prend la couleur du toit. */
function bloc(x0, y0, w, d, h, z0 = 0) {
	const [g, dr, haut] = pave(x0, y0, w, d, h, z0);
	return [g, dr, ['t', haut[1]]];
}
/** Ouverture sur la face gauche (plan y), de x0 à x1, de z à z + h. */
const ouvG = (x0, x1, y, z, h) => ['o', poly([x0, y, z], [x1, y, z], [x1, y, z + h], [x0, y, z + h])];
/** Ouverture sur la face droite (plan x), de y0 à y1, de z à z + h. */
const ouvD = (x, y0, y1, z, h) => ['o', poly([x, y0, z], [x, y1, z], [x, y1, z + h], [x, y0, z + h])];
/** Mât et pavillon d'une autorité publique (mairie, préfecture, siège) ; le pavillon prend la couleur du toit. */
const mat = (x, y, z0, h) => [...pave(x, y, 0.35, 0.35, h, z0), ['t', poly([x, y + 0.35, z0 + h - 2], [x, y + 3.2, z0 + h - 2.3], [x, y + 3.2, z0 + h - 0.5], [x, y + 0.35, z0 + h])]];

const FORMES = {
	mairie: [
		...pave(0, 0, 12, 5, 5),
		...toitX(0, 0, 12, 5, 5, 2.4),
		ouvG(1, 3.6, 5, 2.6, 1.4),
		ouvG(8.4, 11, 5, 2.6, 1.4),
		...pave(4.4, -0.4, 3.2, 5.8, 6.6),
		...pyramide(4.4, -0.4, 3.2, 5.8, 6.6, 2.6),
		ouvG(5.3, 6.7, 5.4, 0, 2.6),
		ouvG(5.5, 6.5, 5.4, 4.2, 1.2),
		...mat(5.85, 2.3, 9.2, 4.6)
	],
	siege: [
		...bloc(0, 0, 12, 7, 6),
		ouvG(0.8, 11.2, 7, 1.2, 1.2),
		ouvG(0.8, 11.2, 7, 3.6, 1.2),
		ouvD(12, 0.8, 6.2, 1.2, 1.2),
		ouvD(12, 0.8, 6.2, 3.6, 1.2),
		...bloc(2, 1.4, 6.5, 4.2, 2.6, 6),
		ouvG(2.6, 7.9, 5.6, 6.8, 1.1),
		...mat(10.4, 1.2, 6, 4.8)
	],
	prefecture: [
		...pave(0, 0, 14, 6, 5.5),
		...toitX(0, 0, 14, 6, 5.5, 2.2),
		ouvG(1, 4.4, 6, 2.4, 1.3),
		ouvG(9.6, 13, 6, 2.4, 1.3),
		...pave(5.2, -0.2, 3.6, 6.8, 6.4),
		['t', poly([5.2, 6.6, 6.4], [8.8, 6.6, 6.4], [7, 6.6, 8.6])],
		...[5.5, 6.4, 7.3, 8.2].map((x) => ouvG(x, x + 0.45, 6.62, 0.4, 5.4)),
		...mat(6.85, 2.8, 6.4, 5.2)
	],
	administration: [
		...bloc(0, 0, 11, 6, 7),
		...[1.4, 3.4, 5.3].flatMap((z) => [ouvG(0.8, 10.2, 6, z, 1.1), ouvD(11, 0.8, 5.2, z, 1.1)]),
		ouvG(4.8, 6.2, 6, 0, 1.2),
		...bloc(4.2, 6, 2.6, 1.4, 0.3, 1.1)
	],
	guichet: [
		...bloc(0, 0, 10, 5, 3.8),
		ouvG(0.8, 3.4, 5, 0.9, 1.5),
		ouvG(6.6, 9.2, 5, 0.9, 1.5),
		ouvG(4.2, 5.8, 5, 0, 2.3),
		ouvD(10, 1, 4, 1, 1.5),
		['t', poly([0.4, 5, 3], [9.6, 5, 3], [9.6, 6.7, 2.4], [0.4, 6.7, 2.4])]
	],
	justice: [
		...pave(-0.7, -0.7, 12.4, 8.4, 0.8),
		...pave(0, 0, 11, 7, 5.2, 0.8),
		...[1, 3.3, 5.6, 7.9].map((x) => ouvG(x, x + 1.4, 7, 0.8, 4.2)),
		...toitY(0, 0, 11, 7, 6, 2.6)
	],
	securite: [
		...bloc(0, 0, 9, 6, 4.4),
		ouvG(0.8, 2.2, 6, 1.6, 1.4),
		ouvG(4.2, 5.6, 6, 1.6, 1.4),
		ouvG(2.6, 3.8, 6, 0, 2.4),
		...bloc(6.4, 0.4, 2.6, 2.6, 8.2),
		ouvD(9, 0.9, 2.5, 5.6, 1.6),
		...pave(7.55, 1.55, 0.3, 0.3, 3.6, 8.2)
	],
	chambre: [
		...pave(0, 0, 9, 6, 5),
		...pyramide(0, 0, 9, 6, 5, 3.2),
		...[0.6, 2.8].flatMap((z) => [ouvG(0.8, 2.4, 6, z, 1.4), ouvG(6.6, 8.2, 6, z, 1.4), ouvD(9, 0.9, 2.3, z, 1.4), ouvD(9, 3.7, 5.1, z, 1.4)]),
		ouvG(3.8, 5.2, 6, 0, 2.6)
	],
	ferme: [...tour(11.2, 2.6, 1.6, 7.5, 1.8), ...pave(0, 0, 9, 5.5, 3.6), ...toitX(0, 0, 9, 5.5, 3.6, 3), ouvG(3.2, 5.8, 5.5, 0, 2.6)],
	usine: [
		...tour(1.4, 1.2, 0.85, 11, 0),
		...pave(0, 0, 12, 7, 3.2),
		...[0, 3, 6, 9].flatMap((x) => [['t', poly([x, 0, 3.2], [x, 7, 3.2], [x + 3, 7, 5.4], [x + 3, 0, 5.4])], ['o', poly([x + 3, 0, 3.2], [x + 3, 7, 3.2], [x + 3, 7, 5.4], [x + 3, 0, 5.4])]]),
		ouvG(4.6, 7.4, 7, 0, 2.4)
	],
	atelier: [
		...pave(9, 0.5, 0.6, 0.6, 12),
		...pave(0, 2, 7, 5, 3.2),
		...toitX(0, 2, 7, 5, 3.2, 1.6),
		ouvG(2, 5, 7, 0, 2.4),
		...bloc(1.5, 0.5, 11, 0.6, 0.5, 11.6),
		['o', poly([4, 0.8, 11.6], [4.2, 0.8, 11.6], [4.2, 0.8, 6.4], [4, 0.8, 6.4])]
	],
	commerce: [
		...bloc(0, 0, 9, 6, 4.2),
		ouvG(0.8, 4.8, 6, 0.4, 2.2),
		ouvG(5.8, 7.4, 6, 0, 2.6),
		ouvD(9, 1, 5, 2.9, 0.9),
		...[0, 1, 2, 3, 4, 5].map((i) => [i % 2 ? 'h' : 't', poly([0.3 + i * 1.4, 6, 3.2], [1.7 + i * 1.4, 6, 3.2], [1.7 + i * 1.4, 7.6, 2.6], [0.3 + i * 1.4, 7.6, 2.6])])
	],
	entrepot: [...pave(0, 0, 15, 6, 3.2), ...toitX(0, 0, 15, 6, 3.2, 1.1), ...[1.5, 5, 8.5, 12].map((x) => ouvG(x, x + 2, 6, 0, 2.2))],
	// Presse, radio, télévision : un bâtiment bas surmonté d'une antenne à deux traverses.
	media: [
		...bloc(0, 0, 10, 6, 4.4),
		ouvG(0.8, 3.6, 6, 1.4, 1.6),
		ouvG(6.4, 9.2, 6, 1.4, 1.6),
		ouvG(4.4, 5.6, 6, 0, 2.4),
		ouvD(10, 1, 5, 1.4, 1.6),
		...pave(4.6, 2.6, 0.5, 0.5, 9.6, 4.4),
		['o', poly([3.4, 2.85, 11.6], [6.3, 2.85, 11.6], [6.3, 2.85, 11.9], [3.4, 2.85, 11.9])],
		['o', poly([3.9, 2.85, 13.2], [5.8, 2.85, 13.2], [5.8, 2.85, 13.5], [3.9, 2.85, 13.5])]
	],
	bureau: [...bloc(0, 0, 6, 6, 12), ...[1.2, 3.4, 5.6, 7.8, 10].flatMap((z) => [ouvG(0.6, 5.4, 6, z, 1.2), ouvD(6, 0.6, 5.4, z, 1.2)])],
	ecole: [
		...pave(0, 0, 12, 5, 4.2),
		...toitX(0, 0, 12, 5, 4.2, 2.6),
		ouvG(0.8, 4, 5, 1.4, 1.6),
		ouvG(8, 11.2, 5, 1.4, 1.6),
		...pave(4.6, 0, 2.8, 5.8, 4.8),
		...toitY(4.6, 0, 2.8, 5.8, 4.8, 2.4),
		ouvG(5.6, 6.4, 5.8, 5.2, 0.8),
		ouvG(5.4, 6.6, 5.8, 0, 2.4),
		...pave(12.6, 4.4, 0.3, 0.3, 2.8),
		...pave(15.6, 4.4, 0.3, 0.3, 2.8),
		...bloc(12.4, 0.6, 3.8, 4.4, 0.3, 2.8)
	],
	soin: [
		...bloc(0, 0, 11, 7, 5.5),
		...[1.4, 3.4].flatMap((z) => [ouvG(0.8, 10.2, 7, z, 1.1), ouvD(11, 0.8, 6.2, z, 1.1)]),
		...pave(4.4, 3.1, 2.4, 0.8, 0.6, 5.5),
		...pave(5.2, 2.3, 0.8, 2.4, 0.6, 5.5)
	],
	gare: [
		['o', poly([-1.5, 6.4, 0], [14.5, 6.4, 0], [14.5, 6.65, 0], [-1.5, 6.65, 0])],
		['o', poly([-1.5, 7.5, 0], [14.5, 7.5, 0], [14.5, 7.75, 0], [-1.5, 7.75, 0])],
		...pave(0, 0, 13, 4, 4),
		...toitX(0, 0, 13, 4, 4, 2.2),
		ouvG(0.8, 4.6, 4, 1.2, 1.6),
		ouvG(8.4, 12.2, 4, 1.2, 1.6),
		...pave(5.4, 0.6, 2.2, 2.2, 8),
		...pyramide(5.4, 0.6, 2.2, 2.2, 8, 2.4),
		ouvG(6.1, 6.9, 2.8, 6.2, 0.8),
		...bloc(-0.5, 4.3, 14, 1.9, 0.3, 3)
	]
};
export const ACTEURS = Object.fromEntries(Object.entries(FORMES).map(([k, v]) => [k, recentrer(v)]));

// Socle : une marche par échelon du ressort (intercommunalité ou bassin, département, région), centrée sous le pied
// de la maquette ; la maquette est posée sur la dernière marche.
export const MARCHE = 1.3;
export const SOCLES = Object.fromEntries(
	[1, 2, 3].map((n) => [
		n,
		Array.from({ length: n }, (_, i) => {
			const s = 17 - i * 2.6;
			return pave(-s / 2, -s / 2, s, s, MARCHE, i * MARCHE);
		}).flat()
	])
);

/** Ordre d'affichage quand deux lieux se disputent la même place à l'écran : protection, puis type d'édifice.
 * Un ordre d'affichage, jamais un classement publié (RG20) : la liste des lieux reste alphabétique. */
const POIDS_TYPE = { palais: 9, abbaye: 8, chateau: 8, musee: 7, eglise: 6, fort: 6, hopital: 6, porte: 5, halle: 4, pont: 4, prehistoire: 4, site: 3, demeure: 2, croix: 1 };
export const priorite = (p, type) => (p === 2 ? 30 : p === -2 ? 25 : p === 1 ? 20 : p === 0 ? 10 : 0) + (POIDS_TYPE[type] ?? 0);
