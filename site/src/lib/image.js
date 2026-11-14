// Image d'un graphique (F-REU-05) : un SVG autonome, titre, territoire, source et millésime incrustés (RG37),
// et sa version PNG. Tout se fait dans le navigateur, à la demande : rien n'alourdit les pages publiées.

const NS = 'http://www.w3.org/2000/svg';
const POLICE = "'Source Sans 3', 'Source Sans Pro', Arial, sans-serif";
const PROPRIETES = ['fill', 'stroke', 'stroke-width', 'stroke-dasharray', 'opacity', 'font-size', 'font-weight'];

const echapper = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const variable = (nom) => getComputedStyle(document.documentElement).getPropertyValue(nom).trim() || '#4a5468';

/** Coupe un texte en lignes d'au plus `n` caractères, aux espaces. */
function couper(texte, n) {
	const lignes = [];
	let ligne = '';
	for (const mot of String(texte).split(' ')) {
		if (ligne && (ligne + ' ' + mot).length > n) {
			lignes.push(ligne);
			ligne = mot;
		} else ligne = ligne ? `${ligne} ${mot}` : mot;
	}
	if (ligne) lignes.push(ligne);
	return lignes;
}

/** Copie du SVG affiché, styles calculés recopiés sur chaque élément (les variables CSS ne survivent pas hors de la page). */
function corpsDepuisSvg(svg) {
	const copie = svg.cloneNode(true);
	const origines = [svg, ...svg.querySelectorAll('*')];
	const copies = [copie, ...copie.querySelectorAll('*')];
	origines.forEach((o, i) => {
		const c = copies[i];
		const style = getComputedStyle(o);
		const declarations = PROPRIETES.map((p) => `${p}:${style.getPropertyValue(p)}`).join(';');
		c.setAttribute('style', `${declarations};font-family:${POLICE}`);
		c.removeAttribute('class');
	});
	// La zone de survol transparente et le repère de survol ne servent qu'à l'écran.
	copie.querySelectorAll('rect[fill="transparent"], line.repere').forEach((e) => e.remove());
	const l = Number(svg.getAttribute('width')) || svg.getBoundingClientRect().width;
	const h = Number(svg.getAttribute('height')) || svg.getBoundingClientRect().height;
	return { contenu: copie.innerHTML, largeur: l, hauteur: h };
}

/** Barres horizontales dessinées d'après les données de la vue (le graphique de la page est en HTML). */
function corpsBarres(vue, largeur) {
	const suffixe = vue.unite === '%' ? ' %' : '';
	const max = Math.max(...vue.lignes.flatMap((l) => [l.mesure, ...(l.refs ?? []).map((r) => r.mesure)]), 1e-9);
	const gauche = 200;
	const droite = 70;
	const piste = largeur - gauche - droite;
	const pas = 24;
	const refs = vue.references ?? [];
	const couleurs = [variable('--donnees-reference'), variable('--terre')];
	let s = '';
	vue.lignes.forEach((l, i) => {
		const y = i * pas;
		const nom = l.libelle.length > 34 ? `${l.libelle.slice(0, 33)}…` : l.libelle;
		s += `<text x="${gauche - 8}" y="${y + 15}" text-anchor="end" style="font-size:12px;fill:#14213d;font-family:${POLICE}">${echapper(nom)}</text>`;
		s += `<rect x="${gauche}" y="${y + 4}" width="${Math.max(0, (l.mesure / max) * piste).toFixed(1)}" height="14" style="fill:${variable('--donnees-seq-4')}" />`;
		(l.refs ?? []).forEach((r) => {
			const x = (gauche + (r.mesure / max) * piste).toFixed(1);
			const k = Math.max(0, refs.indexOf(r.nom));
			s += `<line x1="${x}" x2="${x}" y1="${y + 1}" y2="${y + 21}" style="stroke:${couleurs[k % 2]};stroke-width:2" />`;
		});
		s += `<text x="${largeur - droite + 6}" y="${y + 15}" style="font-size:12px;fill:#14213d;font-family:${POLICE}">${echapper(l.mesure_texte + suffixe)}</text>`;
	});
	const legende = refs.map((r, k) => ({ nom: r, couleur: couleurs[k % 2] }));
	return { contenu: s, largeur, hauteur: vue.lignes.length * pas, legende };
}

/** Légende lue sous le graphique affiché (pastilles HTML), pour la reporter dans l'image. */
function legendeAffichee(conteneur) {
	return [...(conteneur?.querySelectorAll('.legende-g li') ?? [])].map((li) => {
		const pastille = li.querySelector('span');
		return { nom: li.textContent.trim(), couleur: pastille ? getComputedStyle(pastille).backgroundColor : '#14213d' };
	});
}

/** SVG autonome d'une vue : en-tête, graphique, légende, source. */
export function imageVue(vue, conteneur, { territoire, citationSource }) {
	const svg = conteneur?.querySelector('svg');
	const largeurMin = 640;
	let corps;
	if (svg) corps = { ...corpsDepuisSvg(svg), legende: legendeAffichee(conteneur) };
	else corps = corpsBarres(vue, largeurMin);
	const L = Math.max(largeurMin, Math.round(corps.largeur));
	const marge = 16;
	const titre = couper(vue.titre, 70);
	const sous = `${territoire}${vue.periode ? ` · ${vue.periode.replace('-', ' à ')}` : ''}`;
	const pied = couper(citationSource, Math.floor((L - 2 * marge) / 6));
	let y = marge + 18;
	let s = '';
	for (const t of titre) {
		s += `<text x="${marge}" y="${y}" style="font-size:17px;font-weight:700;fill:#14213d;font-family:${POLICE}">${echapper(t)}</text>`;
		y += 22;
	}
	s += `<text x="${marge}" y="${y}" style="font-size:13px;fill:#4a5468;font-family:${POLICE}">${echapper(sous)}</text>`;
	y += 16;
	s += `<g transform="translate(${Math.round((L - corps.largeur) / 2)},${y})">${corps.contenu}</g>`;
	y += corps.hauteur + 18;
	if (corps.legende?.length) {
		let x = marge;
		for (const l of corps.legende) {
			s += `<rect x="${x}" y="${y - 10}" width="12" height="12" style="fill:${l.couleur}" />`;
			s += `<text x="${x + 17}" y="${y}" style="font-size:12px;fill:#14213d;font-family:${POLICE}">${echapper(l.nom)}</text>`;
			x += 30 + l.nom.length * 6.5;
			if (x > L - 120) {
				x = marge;
				y += 18;
			}
		}
		y += 22;
	}
	for (const p of pied) {
		s += `<text x="${marge}" y="${y}" style="font-size:11px;fill:#4a5468;font-family:${POLICE}">${echapper(p)}</text>`;
		y += 15;
	}
	const H = Math.round(y + marge - 8);
	return {
		texte: `<svg xmlns="${NS}" width="${L}" height="${H}" viewBox="0 0 ${L} ${H}"><rect width="100%" height="100%" fill="#ffffff"/>${s}</svg>`,
		largeur: L,
		hauteur: H
	};
}

function enregistrer(nom, blob) {
	const a = document.createElement('a');
	a.href = URL.createObjectURL(blob);
	a.download = nom;
	a.click();
	setTimeout(() => URL.revokeObjectURL(a.href), 1000);
}

export function enregistrerSvg(nom, image) {
	enregistrer(`${nom}.svg`, new Blob([image.texte], { type: 'image/svg+xml' }));
}

/** PNG en double résolution, pour une diapositive. */
export function enregistrerPng(nom, image) {
	const img = new Image();
	img.onload = () => {
		const canvas = document.createElement('canvas');
		canvas.width = image.largeur * 2;
		canvas.height = image.hauteur * 2;
		const ctx = canvas.getContext('2d');
		ctx.scale(2, 2);
		ctx.drawImage(img, 0, 0);
		canvas.toBlob((b) => b && enregistrer(`${nom}.png`, b), 'image/png');
	};
	img.src = `data:image/svg+xml;charset=utf-8,${encodeURIComponent(image.texte)}`;
}
