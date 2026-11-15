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

/** Ordre d'affichage quand deux lieux se disputent la même place à l'écran : protection, puis type d'édifice.
 * Un ordre d'affichage, jamais un classement publié (RG20) : la liste des lieux reste alphabétique. */
const POIDS_TYPE = { palais: 9, abbaye: 8, chateau: 8, musee: 7, eglise: 6, fort: 6, hopital: 6, porte: 5, halle: 4, pont: 4, prehistoire: 4, site: 3, demeure: 2, croix: 1 };
export const priorite = (p, type) => (p === 2 ? 30 : p === -2 ? 25 : p === 1 ? 20 : p === 0 ? 10 : 0) + (POIDS_TYPE[type] ?? 0);
