// Géométrie des fonds de carte publiés par `proto publier` : chemins SVG compacts « M x y l dx dy dx dy … z ».
// Partagé par le serveur (cadre initial d'une page, pré-rendu) et par la carte d'accueil (cadrage, animation).

/** Boîte [x0, y0, x1, y1] d'un chemin du fond : coordonnées absolues après « M », relatives après « l ». */
export function boite(d) {
	let x0 = Infinity;
	let y0 = Infinity;
	let x1 = -Infinity;
	let y1 = -Infinity;
	for (const morceau of d.split('M').slice(1)) {
		const n = morceau.match(/-?\d+(?:\.\d+)?/g)?.map(Number) ?? [];
		let x = n[0];
		let y = n[1];
		for (let i = 0; i < n.length; i += 2) {
			if (i > 0) {
				x += n[i];
				y += n[i + 1];
			}
			if (x < x0) x0 = x;
			if (x > x1) x1 = x;
			if (y < y0) y0 = y;
			if (y > y1) y1 = y;
		}
	}
	return Number.isFinite(x0) ? [x0, y0, x1, y1] : null;
}

/** Plus petite boîte qui contient toutes les boîtes données. */
export function unir(boites) {
	const b = boites.filter(Boolean);
	if (!b.length) return null;
	return [Math.min(...b.map((x) => x[0])), Math.min(...b.map((x) => x[1])), Math.max(...b.map((x) => x[2])), Math.max(...b.map((x) => x[3]))];
}

/** Cadre {x, y, l, h} qui montre une boîte avec une marge, au rapport largeur / hauteur de la carte, sans sortir du
 * fond plus que nécessaire. `min` : largeur minimale, pour qu'une petite commune ne soit pas agrandie à l'excès. */
export function cadrer(b, rapport, fond, marge = 0.12, min = 140) {
	if (!b) return { x: 0, y: 0, l: fond.largeur, h: fond.largeur / rapport };
	let l = Math.max(min, (b[2] - b[0]) * (1 + 2 * marge));
	let h = Math.max(l / rapport, (b[3] - b[1]) * (1 + 2 * marge));
	l = h * rapport;
	return { x: (b[0] + b[2]) / 2 - l / 2, y: (b[1] + b[3]) / 2 - h / 2, l, h };
}

/** Cadre de tout le département au rapport de la carte. */
export const cadreDepartement = (fond, rapport) => cadrer([0, 0, fond.largeur, fond.hauteur], rapport, fond, 0.02, 0);

/** Interpolation entre deux cadres, pour un déplacement de caméra doux (t de 0 à 1). Le zoom suit une progression
 * géométrique : on ne survole pas trop vite le département quand on plonge vers une commune. */
export function entre(a, b, t) {
	const e = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
	const l = a.l * Math.pow(b.l / a.l, e);
	const k = a.l === b.l ? e : (a.l - l) / (a.l - b.l);
	const cx = a.x + a.l / 2 + (b.x + b.l / 2 - a.x - a.l / 2) * k;
	const cy = a.y + a.h / 2 + (b.y + b.h / 2 - a.y - a.h / 2) * k;
	const h = (l * a.h) / a.l + ((l * b.h) / b.l - (l * a.h) / a.l) * e;
	return { x: cx - l / 2, y: cy - h / 2, l, h };
}
