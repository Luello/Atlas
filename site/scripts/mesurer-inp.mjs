// INP de la carte d'accueil des territoires (H2), en laboratoire : vraie fenêtre Google Chrome (pas sans affichage),
// largeur 375 px, processeur ralenti 4 fois, gestes réels à la souris et au clavier, 3 passages.
//
//   node scripts/mesurer-inp.mjs [--dossier build] [--sortie ../donnees/sorties/inp] [--passages 3] [--ralenti 4]
//                                [--port 0] [--trace] [--pages /communes/21231-dijon/,/departements/21-cote-d-or/]
//                                [--chrome "C:/Program Files/Google/Chrome/Application/chrome.exe"]
//
// Sans dépendance : Chrome est piloté par le protocole DevTools (WebSocket intégré à Node 22) et le site construit est
// servi par un petit serveur statique sans compression, sur un port libre choisi par le système (comme la tâche
// `mesurer` de taches.py). Un profil Chrome neuf et temporaire est créé à chaque exécution.
//
// Mesure : un PerformanceObserver sur les entrées « event » (durationThreshold: 16), posé avant tout script de la page.
// La durée d'une interaction est celle de sa plus longue entrée (de l'appui jusqu'à l'image suivante, arrondie à 8 ms
// par le navigateur) ; elle se décompose en délai d'entrée, traitement des gestionnaires et présentation. Les entrées
// « long-animation-frame » (images de plus de 50 ms) qui la recouvrent disent ce qui a coûté : scripts, styles et mise
// en page forcés par un script, puis calcul des styles et mise en page de l'image. L'INP d'une page pour un passage est
// sa pire interaction (moins de 50 interactions par passage).
//
// Avec --trace, un passage de plus, non compté dans les chiffres, enregistre une trace de performance pendant chaque
// geste et répartit le temps du fil principal entre script, calcul des styles, mise en page, rendu et le reste.
import { spawn } from 'node:child_process';
import { createReadStream, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { cpus, tmpdir } from 'node:os';
import { extname, join, normalize, resolve, sep } from 'node:path';

// ---------------------------------------------------------------- réglages
const ARGS = lireArguments(process.argv.slice(2));
const DOSSIER = resolve(ARGS.dossier ?? 'build');
const SORTIE = resolve(ARGS.sortie ?? '../donnees/sorties/inp');
const PASSAGES = Number(ARGS.passages ?? 3);
const RALENTI = Number(ARGS.ralenti ?? 4);
const PORT = Number(ARGS.port ?? 0);
const TRACE = Boolean(ARGS.trace);
const PAGES = (ARGS.pages ?? '/communes/21231-dijon/,/communes/21425-montbard/,/intercommunalites/242101434-cc-du-pays-chatillonnais/,/departements/21-cote-d-or/').split(',');
const CHROME = ARGS.chrome ?? process.env.CHROME_PATH ?? cheminChrome();
// Fenêtre de téléphone, comme les mesures du 6 au 11 novembre (375 × 812, densité 2, souris).
const ECRAN = { width: 375, height: 812, deviceScaleFactor: 2, mobile: false };
const APRES_GESTE = 1200; // ms : les caméras de la carte durent de 260 à 760 ms ; le geste suivant part au repos
const SURVOL = 300; // ms entre l'arrivée du pointeur et l'appui, comme une main réelle

function lireArguments(liste) {
	const a = {};
	for (let i = 0; i < liste.length; i++) {
		const m = liste[i].match(/^--([a-z]+)(?:=(.*))?$/);
		if (!m) throw new Error(`Argument inattendu : ${liste[i]}`);
		if (m[2] !== undefined) a[m[1]] = m[2];
		else if (liste[i + 1] && !liste[i + 1].startsWith('--')) a[m[1]] = liste[++i];
		else a[m[1]] = true;
	}
	return a;
}
function cheminChrome() {
	const candidats = {
		win32: ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe', `${process.env.LOCALAPPDATA}/Google/Chrome/Application/chrome.exe`],
		darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'],
		linux: ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable']
	}[process.platform] ?? [];
	const c = candidats.find((p) => existsSync(p));
	if (!c) throw new Error('Google Chrome introuvable : préciser --chrome <chemin> ou la variable CHROME_PATH.');
	return c;
}
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
const arrondi = (x) => (x === null || x === undefined ? null : Math.round(x));
const mediane = (l) => {
	const v = l.filter((x) => typeof x === 'number').sort((a, b) => a - b);
	if (!v.length) return null;
	return v.length % 2 ? v[(v.length - 1) / 2] : (v[v.length / 2 - 1] + v[v.length / 2]) / 2;
};

// ---------------------------------------------------------------- serveur statique, sans compression
const TYPES = {
	'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.mjs': 'text/javascript; charset=utf-8',
	'.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml',
	'.woff2': 'font/woff2', '.woff': 'font/woff', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp',
	'.ico': 'image/x-icon', '.txt': 'text/plain; charset=utf-8', '.csv': 'text/csv; charset=utf-8',
	'.xml': 'application/xml; charset=utf-8', '.pdf': 'application/pdf', '.webmanifest': 'application/manifest+json'
};
function servir(racine) {
	const base = racine.endsWith(sep) ? racine : racine + sep;
	const serveur = createServer((req, res) => {
		let chemin;
		try {
			chemin = decodeURIComponent(new URL(req.url, 'http://local').pathname);
		} catch {
			res.writeHead(400).end();
			return;
		}
		let fichier = normalize(join(racine, chemin));
		if (fichier !== racine && !fichier.startsWith(base)) {
			res.writeHead(403).end();
			return;
		}
		let s = statSync(fichier, { throwIfNoEntry: false });
		if (s?.isDirectory()) {
			if (!chemin.endsWith('/')) {
				res.writeHead(301, { location: chemin + '/' }).end();
				return;
			}
			fichier = join(fichier, 'index.html');
			s = statSync(fichier, { throwIfNoEntry: false });
		}
		if (!s?.isFile()) {
			res.writeHead(404, { 'content-type': 'text/plain; charset=utf-8' }).end('introuvable');
			return;
		}
		res.writeHead(200, { 'content-type': TYPES[extname(fichier)] ?? 'application/octet-stream', 'content-length': s.size });
		if (req.method === 'HEAD') res.end();
		else createReadStream(fichier).pipe(res);
	});
	return new Promise((ok, ko) => {
		serveur.once('error', ko);
		serveur.listen(PORT, '127.0.0.1', () => ok(serveur));
	});
}

// ---------------------------------------------------------------- Chrome et protocole DevTools
class Cdp {
	constructor(ws) {
		this.ws = ws;
		this.n = 0;
		this.attente = new Map();
		this.ecouteurs = new Set();
		ws.addEventListener('message', (m) => {
			const msg = JSON.parse(m.data);
			if (msg.id) {
				const a = this.attente.get(msg.id);
				if (!a) return;
				this.attente.delete(msg.id);
				clearTimeout(a.minuteur);
				if (msg.error) a.ko(new Error(`${a.methode} : ${msg.error.message}`));
				else a.ok(msg.result);
			} else for (const f of this.ecouteurs) f(msg);
		});
	}
	envoyer(method, params = {}, sessionId, delai = 60000) {
		const id = ++this.n;
		return new Promise((ok, ko) => {
			const minuteur = setTimeout(() => {
				this.attente.delete(id);
				ko(new Error(`${method} : pas de réponse en ${delai / 1000} s`));
			}, delai);
			this.attente.set(id, { ok, ko, methode: method, minuteur });
			this.ws.send(JSON.stringify({ id, method, params, ...(sessionId ? { sessionId } : {}) }));
		});
	}
	ecouter(f) {
		this.ecouteurs.add(f);
		return () => this.ecouteurs.delete(f);
	}
}

async function lancerChrome() {
	const profil = mkdtempSync(join(tmpdir(), 'inp-chrome-'));
	const proc = spawn(
		CHROME,
		[
			'--remote-debugging-port=0', `--user-data-dir=${profil}`, '--no-first-run', '--no-default-browser-check',
			'--disable-extensions', '--disable-sync', '--disable-default-apps', '--disable-component-update',
			'--disable-background-networking', '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding',
			'--disable-background-timer-throttling', '--window-position=0,0', '--window-size=430,900', 'about:blank'
		],
		{ stdio: 'ignore' }
	);
	const fichier = join(profil, 'DevToolsActivePort');
	let lignes = [];
	for (let i = 0; i < 300 && lignes.length < 2; i++) {
		await pause(100);
		if (existsSync(fichier)) lignes = readFileSync(fichier, 'utf-8').trim().split(/\r?\n/);
	}
	if (lignes.length < 2) throw new Error('Chrome n’a pas ouvert son port de débogage.');
	const ws = new WebSocket(`ws://127.0.0.1:${lignes[0]}${lignes[1]}`);
	await new Promise((ok, ko) => {
		ws.addEventListener('open', ok, { once: true });
		ws.addEventListener('error', () => ko(new Error('Connexion au protocole DevTools impossible.')), { once: true });
	});
	const cdp = new Cdp(ws);
	const fermer = async () => {
		try {
			await cdp.envoyer('Browser.close', {}, undefined, 5000);
		} catch {
			proc.kill();
		}
		await pause(800);
		rmSync(profil, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 });
	};
	return { cdp, fermer };
}

// Observateur posé avant tout script de la page : interactions, longues images, navigation.
const OBSERVATEUR = `(() => {
	const ev = new Map();
	let trames = [];
	let nav = null;
	let vise = null; // élément que le geste doit toucher
	let masquee = false; // la page a-t-elle cessé d'être affichée pendant le geste ?
	document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'hidden') masquee = true; });
	new PerformanceObserver((l) => {
		for (const e of l.getEntries()) {
			if (!e.interactionId) continue;
			const g = ev.get(e.interactionId) ?? [];
			const c = e.target;
			g.push({ type: e.name, debut: e.startTime, duree: e.duration, tDebut: e.processingStart, tFin: e.processingEnd,
				// null : cible détachée de la page (navigation) ou geste sans cible prévue
				surCible: vise && c ? vise === c || vise.contains(c) : null,
				cible: c ? (c.tagName ?? '').toLowerCase() + (c.id ? '#' + c.id : '') + (typeof c.className === 'string' && c.className ? '.' + c.className.trim().split(/\\s+/).filter((k) => !k.startsWith('svelte-')).join('.') : '') : null });
			ev.set(e.interactionId, g);
		}
	}).observe({ type: 'event', durationThreshold: 16, buffered: true });
	try {
		new PerformanceObserver((l) => { for (const e of l.getEntries()) trames.push(e); }).observe({ type: 'long-animation-frame', buffered: true });
	} catch {}
	const court = (u) => (u ?? '').replace(location.origin, '').replace(/^\\/_app\\/immutable\\//, '');
	const somme = (l, f) => l.reduce((n, x) => n + (f(x) || 0), 0);
	const resumer = (t) => ({
		debut: t.startTime, duree: t.duration, blocage: t.blockingDuration,
		scripts: somme(t.scripts, (s) => s.duration),
		forces: somme(t.scripts, (s) => s.forcedStyleAndLayoutDuration),
		rendu: t.renderStart ? t.startTime + t.duration - t.renderStart : 0,
		stylesEtMiseEnPage: t.styleAndLayoutStart ? t.startTime + t.duration - t.styleAndLayoutStart : 0,
		principaux: [...t.scripts].sort((a, b) => b.duration - a.duration).slice(0, 3).map((s) => ({
			invocation: s.invoker, type: s.invokerType, source: court(s.sourceURL) + (s.sourceFunctionName ? ' ' + s.sourceFunctionName : ''),
			duree: s.duration, forces: s.forcedStyleAndLayoutDuration }))
	});
	window.__inp = {
		vider() { ev.clear(); trames = []; nav = null; masquee = document.visibilityState === 'hidden'; },
		viser(el) { vise = el ?? null; },
		ancre(nom) { return performance.mark(nom).startTime; },
		etatNav() { return nav; },
		surveillerNavigation() {
			const depart = location.pathname;
			nav = { depart, change: null, peint: null, arrivee: null };
			const n = nav;
			const tour = () => {
				if (nav !== n) return;
				if (location.pathname !== depart) {
					n.change = performance.now();
					n.arrivee = location.pathname;
					setTimeout(() => (n.peint = performance.now()));
					return;
				}
				requestAnimationFrame(tour);
			};
			requestAnimationFrame(tour);
		},
		lire() {
			const interactions = [...ev.entries()].map(([id, g]) => {
				const longue = g.reduce((a, b) => (b.duree > a.duree ? b : a));
				const debut = longue.debut;
				const fin = longue.debut + longue.duree;
				// Décomposition de la plus longue entrée, avec les entrées suivantes peintes dans la même image
				// (pointerup puis click) ; l'intervalle entre l'appui et le relâcher n'en fait pas partie.
				const memeImage = g.filter((x) => x.debut >= debut && Math.abs(x.debut + x.duree - fin) <= 8);
				const tDebut = longue.tDebut;
				const tFin = Math.max(longue.tFin, ...memeImage.map((x) => x.tFin));
				return {
					id, types: g.map((x) => x.type), cible: longue.cible, surCible: g.some((x) => x.surCible === true) ? true : g.some((x) => x.surCible === false) ? false : null,
					debut, duree: longue.duree,
					delaiEntree: Math.max(0, tDebut - debut), traitement: Math.max(0, tFin - tDebut), presentation: Math.max(0, fin - tFin),
					trames: trames.filter((t) => t.startTime < fin && t.startTime + t.duration > debut).map(resumer)
				};
			});
			return { interactions, trames: trames.map(resumer), nav, masquee: masquee || document.visibilityState === 'hidden' };
		}
	};
})();`;

class Onglet {
	constructor(cdp, sessionId, targetId) {
		this.cdp = cdp;
		this.sessionId = sessionId;
		this.targetId = targetId;
		this.enCours = new Set();
		this.dernierReseau = Date.now();
		this.arreter = cdp.ecouter((m) => {
			if (m.sessionId !== sessionId) return;
			if (m.method === 'Network.requestWillBeSent') this.enCours.add(m.params.requestId);
			if (m.method === 'Network.loadingFinished' || m.method === 'Network.loadingFailed') this.enCours.delete(m.params.requestId);
			if (m.method?.startsWith('Network.')) this.dernierReseau = Date.now();
		});
	}
	envoyer(method, params, delai) {
		return this.cdp.envoyer(method, params, this.sessionId, delai);
	}
	evenement(nom, delai = 30000) {
		return new Promise((ok, ko) => {
			const minuteur = setTimeout(() => {
				arret();
				ko(new Error(`${nom} : rien en ${delai / 1000} s`));
			}, delai);
			const arret = this.cdp.ecouter((m) => {
				if (m.sessionId === this.sessionId && m.method === nom) {
					clearTimeout(minuteur);
					arret();
					ok(m.params);
				}
			});
		});
	}
	async evaluer(expression) {
		const r = await this.envoyer('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true });
		if (r.exceptionDetails) throw new Error(`Script de mesure : ${r.exceptionDetails.exception?.description ?? r.exceptionDetails.text}`);
		return r.result.value;
	}
	async reseauAuRepos(calme = 800, max = 20000) {
		const t0 = Date.now();
		while (Date.now() - t0 < max) {
			if (!this.enCours.size && Date.now() - this.dernierReseau > calme) return true;
			await pause(100);
		}
		return false;
	}
	async souris(type, x, y, extra = {}) {
		await this.envoyer('Input.dispatchMouseEvent', { type, x, y, button: 'left', ...extra });
	}
	async touche(cle) {
		const t = {
			ArrowDown: { key: 'ArrowDown', code: 'ArrowDown', windowsVirtualKeyCode: 40 },
			ArrowUp: { key: 'ArrowUp', code: 'ArrowUp', windowsVirtualKeyCode: 38 }
		}[cle] ?? { key: cle, code: /^\d$/.test(cle) ? `Digit${cle}` : cle, windowsVirtualKeyCode: cle.toUpperCase().charCodeAt(0), text: cle };
		await this.envoyer('Input.dispatchKeyEvent', { type: t.text ? 'keyDown' : 'rawKeyDown', ...t });
		await pause(60);
		await this.envoyer('Input.dispatchKeyEvent', { type: 'keyUp', key: t.key, code: t.code, windowsVirtualKeyCode: t.windowsVirtualKeyCode });
	}
}

async function ouvrirOnglet(cdp) {
	const { targetId } = await cdp.envoyer('Target.createTarget', { url: 'about:blank' });
	const { sessionId } = await cdp.envoyer('Target.attachToTarget', { targetId, flatten: true });
	const o = new Onglet(cdp, sessionId, targetId);
	await o.envoyer('Page.enable');
	await o.envoyer('Network.enable');
	await o.envoyer('Page.addScriptToEvaluateOnNewDocument', { source: OBSERVATEUR });
	await o.envoyer('Emulation.setDeviceMetricsOverride', ECRAN);
	await o.envoyer('Emulation.setFocusEmulationEnabled', { enabled: true });
	await o.envoyer('Emulation.setCPUThrottlingRate', { rate: RALENTI });
	await o.envoyer('Page.bringToFront');
	return o;
}
async function fermerOnglet(o) {
	o.arreter();
	await o.cdp.envoyer('Target.closeTarget', { targetId: o.targetId }).catch(() => {});
}

// ---------------------------------------------------------------- trace de performance (passage --trace)
async function avecTrace(o, action) {
	const evenements = [];
	const arret = o.cdp.ecouter((m) => {
		if (m.sessionId !== o.sessionId || m.method !== 'Tracing.dataCollected') return;
		for (const e of m.params.value) {
			// On ne garde que ce qui sert au calcul, pour tenir en mémoire.
			if (e.ph === 'X' || e.ph === 'B' || e.ph === 'E') evenements.push({ ph: e.ph, name: e.name, pid: e.pid, tid: e.tid, ts: e.ts, dur: e.dur });
			else if (e.ph === 'M' && e.name === 'thread_name') evenements.push({ ph: 'M', pid: e.pid, tid: e.tid, nom: e.args?.name });
			else if (e.cat?.includes('blink.user_timing')) evenements.push({ ph: 'R', name: e.name, pid: e.pid, tid: e.tid, ts: e.ts });
		}
	});
	await o.envoyer('Tracing.start', {
		transferMode: 'ReportEvents',
		traceConfig: { includedCategories: ['devtools.timeline', 'disabled-by-default-devtools.timeline', 'blink.user_timing', 'toplevel', 'v8.execute'] }
	});
	await pause(150);
	const nomAncre = `inp-ancre-${Date.now()}`;
	const ancre = await o.evaluer(`window.__inp.ancre(${JSON.stringify(nomAncre)})`);
	let resultat;
	try {
		resultat = await action();
	} finally {
		const fin = o.evenement('Tracing.tracingComplete', 60000);
		await o.envoyer('Tracing.end');
		await fin;
		arret();
	}
	return { resultat, trace: { evenements, nomAncre, ancre } };
}

const FAMILLES = [
	['script', /^(FunctionCall|EvaluateScript|EventDispatch|TimerFire|FireAnimationFrame|FireIdleCallback|RunMicrotasks|v8\.|V8\.|MajorGC|MinorGC|BlinkGC|CppGC|GCEvent|ParseScript|CompileScript|CompileCode|CacheScript|StreamingCompile|XHR)/],
	['styles', /^(UpdateLayoutTree|RecalculateStyles|ParseAuthorStyleSheet|StyleInvalidator|InvalidateStyle)/],
	['miseEnPage', /^(Layout|ComputeIntersections|IntersectionObserverController|UpdateLayoutTreeAndLayout)/],
	['rendu', /^(PrePaint|Paint|Layerize|Commit|PaintImage|UpdateLayerTree|UpdateLayer|CompositeLayers|Decode|ScrollLayer|Rasterize|RasterTask|Animation)/]
];
const famille = (nom) => FAMILLES.find(([, r]) => r.test(nom))?.[0] ?? 'autre';

// Temps propre (hors événements imbriqués) du fil principal de la page, réparti par famille, pendant [debut, fin].
function decomposer(trace, debut, fin) {
	const { evenements, nomAncre, ancre } = trace;
	const repere = evenements.find((e) => e.ph === 'R' && e.name === nomAncre);
	if (!repere) return null;
	const pid = repere.pid;
	const tid = evenements.find((e) => e.ph === 'M' && e.pid === pid && e.nom === 'CrRendererMain')?.tid ?? repere.tid;
	const decalage = repere.ts - ancre * 1000; // µs : horloge de la page vers horloge de la trace
	const a = debut * 1000 + decalage;
	const b = fin * 1000 + decalage;
	const ouverts = new Map();
	const liste = [];
	for (const e of evenements) {
		if (e.pid !== pid || e.tid !== tid) continue;
		if (e.ph === 'X' && e.dur > 0) liste.push({ name: e.name, ts: e.ts, dur: e.dur });
		else if (e.ph === 'B') (ouverts.get(e.name) ?? ouverts.set(e.name, []).get(e.name)).push(e.ts);
		else if (e.ph === 'E') {
			const t = ouverts.get(e.name)?.pop();
			if (t !== undefined) liste.push({ name: e.name, ts: t, dur: e.ts - t });
		}
	}
	liste.sort((x, y) => x.ts - y.ts || y.dur - x.dur);
	const pile = [];
	for (const e of liste) {
		e.propre = e.dur;
		while (pile.length && pile.at(-1).ts + pile.at(-1).dur <= e.ts) pile.pop();
		if (pile.length) pile.at(-1).propre -= Math.min(e.dur, pile.at(-1).ts + pile.at(-1).dur - e.ts);
		pile.push(e);
	}
	const parFamille = { script: 0, styles: 0, miseEnPage: 0, rendu: 0, autre: 0 };
	const parNom = new Map();
	for (const e of liste) {
		const recouvre = Math.min(b, e.ts + e.dur) - Math.max(a, e.ts);
		if (recouvre <= 0 || e.propre <= 0) continue;
		const part = (e.propre * recouvre) / e.dur / 1000; // ms, au prorata de la part de l'événement dans la fenêtre
		parFamille[famille(e.name)] += part;
		parNom.set(e.name, (parNom.get(e.name) ?? 0) + part);
	}
	const total = Object.values(parFamille).reduce((n, x) => n + x, 0);
	return {
		fenetre: arrondi(fin - debut),
		occupe: arrondi(total),
		...Object.fromEntries(Object.entries(parFamille).map(([k, v]) => [k, arrondi(v)])),
		principaux: [...parNom].sort((x, y) => y[1] - x[1]).slice(0, 8).map(([n, v]) => [n, arrondi(v)])
	};
}

// ---------------------------------------------------------------- gestes
const CASE_LIEUX = `[...document.querySelectorAll('.salle__calques label')].find((l) => /Lieux clés du patrimoine/.test(l.textContent))?.querySelector('input')`;

// Fait défiler l'élément au centre de l'écran, puis renvoie le point à viser s'il n'est pas masqué.
async function viser(o, trouver) {
	const vu = await o.evaluer(`(() => { const el = (${trouver}); if (!el) return false; el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' }); return true; })()`);
	if (!vu) throw new Error('élément introuvable');
	await pause(250);
	const p = await o.evaluer(`(() => { const el = (${trouver}); const b = el.getBoundingClientRect(); const x = b.left + b.width / 2, y = b.top + b.height / 2;
		const sous = document.elementFromPoint(x, y); return { x, y, libre: !!sous && (sous === el || el.contains(sous)), texte: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 60) }; })()`);
	if (!p.libre) throw new Error('élément masqué au point visé');
	return p;
}

// Commune de la carte la plus proche du centre, cliquable (rien par-dessus), autre que le territoire de la page.
// Carte hiérarchique (bouton « Intercommunalités » enfoncé) : un clic désigne l'intercommunalité de la commune et ne
// mène nulle part dans celle de la page ; sur une page d'intercommunalité, on écarte donc ses propres communes
// (rattachement lu dans /cartes/fond.json, déjà en cache, avant que la mesure commence).
const COMMUNE_VISEE = `(async () => {
	const svg = document.querySelector('.salle__carte svg[role="img"]');
	const r = svg.getBoundingClientRect();
	const ici = (location.pathname.match(/\\/communes\\/([0-9AB]{5})-/) || [])[1];
	const epci = (location.pathname.match(/\\/intercommunalites\\/([0-9]{9})-/) || [])[1];
	const parEpci = /intercommunalit/i.test(document.querySelector('.salle__niveaux button[aria-pressed="true"]')?.textContent ?? '');
	let siennes = new Set();
	if (epci && parEpci) {
		const fond = await (await fetch('/cartes/fond.json')).json();
		siennes = new Set(fond.communes.filter((c) => c.e === epci).map((c) => c.c));
	}
	const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
	const candidats = [];
	for (const p of document.querySelectorAll('.salle__communes:not(.salle__communes--attente) path[data-c]')) {
		if (p.dataset.c === ici || siennes.has(p.dataset.c)) continue;
		const b = p.getBoundingClientRect();
		const x = b.left + b.width / 2, y = b.top + b.height / 2;
		if (x < r.left + 12 || x > r.right - 12 || y < r.top + 12 || y > r.bottom - 12) continue;
		const sous = document.elementFromPoint(x, y);
		if (sous !== p) continue;
		candidats.push({ code: p.dataset.c, x, y, d: Math.hypot(x - cx, y - cy) });
	}
	candidats.sort((a, b) => a.d - b.d || a.code.localeCompare(b.code));
	return candidats[0] ?? null;
})()`;

const GESTES = [
	{ nom: 'mode de lecture : clic sur le 2e', clic: `document.querySelectorAll('.salle__mode')[1]` },
	{ nom: 'mode de lecture : touche 3', touche: '3' },
	{ nom: 'couche : liste déroulante (flèche bas)', liste: `document.querySelector('.salle__choix-mobile select')` },
	{ nom: 'zoom + (bouton)', clic: `document.querySelector('.salle__outils button[aria-label="Agrandir"]')` },
	{ nom: 'zoom − (bouton)', clic: `document.querySelector('.salle__outils button[aria-label="Réduire"]')` },
	{ nom: 'décocher les lieux du patrimoine', clic: CASE_LIEUX },
	{ nom: 'cocher les lieux du patrimoine', clic: CASE_LIEUX },
	{ nom: 'onglet Lecture', clic: `document.querySelector('#onglet-lecture')` },
	{ nom: 'couche : bouton de l’onglet Lecture', clic: `document.querySelector('.salle__lecture-titre[aria-pressed="false"]')` },
	{ nom: 'onglet Lieux', clic: `document.querySelector('#onglet-lieux')` },
	{ nom: 'monument de la liste', clic: `document.querySelector('.salle__lieux-liste button')` },
	{ nom: 'revenir au cadre (bouton ⌖)', clic: `document.querySelector('.salle__outils button[aria-label^="Revenir au cadre"]')` },
	{ nom: 'commune sur la carte (navigation)', carte: true }
];

// Vise l'élément et pose le pointeur dessus, puis vérifie qu'il est toujours sous le pointeur : la mise en page peut
// bouger entre-temps (défilement, chargement tardif). Le 15 novembre, un clic visant un mode est tombé sur la liste
// des couches. Trois essais ; l'élément retenu sert ensuite à contrôler la cible réelle de l'interaction.
async function viserEtSurvoler(o, trouver) {
	for (let essai = 0; essai < 3; essai++) {
		const p = await viser(o, trouver);
		await o.souris('mouseMoved', p.x, p.y);
		await pause(SURVOL);
		const bon = await o.evaluer(`(() => { const el = (${trouver}); const sous = document.elementFromPoint(${p.x}, ${p.y});
			const bon = !!el && !!sous && (sous === el || el.contains(sous)); if (bon) window.__inp.viser(el); return bon; })()`);
		if (bon) return p;
	}
	throw new Error('la cible a bougé sous le pointeur, trois fois de suite');
}

// La page doit être affichée : réduite ou masquée, elle ne peint plus et ne produit aucune mesure.
async function assurerAffichage(o) {
	const etat = () => o.evaluer('document.visibilityState');
	if ((await etat()) === 'visible') return true;
	const { windowId } = await o.cdp.envoyer('Browser.getWindowForTarget', { targetId: o.targetId });
	await o.cdp.envoyer('Browser.setWindowBounds', { windowId, bounds: { windowState: 'normal' } }).catch(() => {});
	await o.envoyer('Page.bringToFront');
	await pause(1000);
	return (await etat()) === 'visible';
}

async function jouer(o, g) {
	let info = {};
	await o.evaluer('window.__inp.viser(null)');
	// Préparation, hors mesure : défilement, pointeur posé sur la cible.
	if (g.clic) {
		const p = await viserEtSurvoler(o, g.clic);
		info.cible = p.texte;
		return { info, agir: async () => {
			await o.souris('mousePressed', p.x, p.y, { buttons: 1, clickCount: 1 });
			await pause(70);
			await o.souris('mouseReleased', p.x, p.y, { buttons: 0, clickCount: 1 });
		} };
	}
	if (g.touche) {
		// Le raccourci est ignoré dans un champ de saisie ou une liste : le focus n'y reste pas.
		await o.evaluer(`(() => { const a = document.activeElement; if (a && ['INPUT', 'SELECT', 'TEXTAREA'].includes(a.tagName)) a.blur(); })()`);
		return { info, agir: () => o.touche(g.touche) };
	}
	if (g.liste) {
		const n = await o.evaluer(`(() => { const s = (${g.liste}); if (!s) return -1; s.scrollIntoView({ block: 'center', behavior: 'instant' }); s.focus(); window.__inp.viser(s); return s.options.length; })()`);
		if (n < 0) throw new Error('liste introuvable');
		if (n < 2) throw new Error('une seule couche dans ce mode');
		await pause(250);
		return { info, agir: () => o.touche('ArrowDown') };
	}
	if (g.carte) {
		await o.evaluer(`document.querySelector('.salle__carte svg[role="img"]').scrollIntoView({ block: 'center', behavior: 'instant' })`);
		await pause(300);
		const c = await o.evaluer(COMMUNE_VISEE);
		if (!c) throw new Error('aucune commune cliquable dans le cadre');
		info.cible = c.code;
		await o.souris('mouseMoved', c.x, c.y);
		await pause(SURVOL);
		const bon = await o.evaluer(`(() => { const p = document.elementFromPoint(${c.x}, ${c.y})?.closest('path[data-c]');
			const bon = p?.dataset.c === ${JSON.stringify(c.code)}; if (bon) window.__inp.viser(p); return bon; })()`);
		if (!bon) throw new Error('la commune visée a bougé sous le pointeur');
		return { info, navigation: true, agir: async () => {
			await o.evaluer('window.__inp.surveillerNavigation()');
			await o.souris('mousePressed', c.x, c.y, { buttons: 1, clickCount: 1 });
			await pause(70);
			await o.souris('mouseReleased', c.x, c.y, { buttons: 0, clickCount: 1 });
		} };
	}
	throw new Error('geste inconnu');
}

async function mesurerGeste(o, g, tracer) {
	if (!(await assurerAffichage(o))) throw new Error('page masquée (fenêtre réduite ?)');
	const prep = await jouer(o, g);
	const executer = async () => {
		await o.evaluer('window.__inp.vider()');
		await prep.agir();
		if (prep.navigation) {
			for (let i = 0; i < 75; i++) {
				await pause(200);
				const n = await o.evaluer('window.__inp.etatNav()');
				if (n?.peint) break;
			}
			await o.reseauAuRepos(600, 15000);
		}
		await pause(APRES_GESTE);
		return o.evaluer('window.__inp.lire()');
	};
	let lu;
	let trace = null;
	if (tracer) ({ resultat: lu, trace } = await avecTrace(o, executer));
	else lu = await executer();
	const pire = lu.interactions.reduce((a, b) => (!a || b.duree > a.duree ? b : a), null);
	const r = {
		geste: g.nom,
		...prep.info,
		duree: pire ? pire.duree : null, // null : aucune interaction de 16 ms ou plus
		interactions: lu.interactions.map((x) => ({
			types: [...new Set(x.types)].join('+'), cible: x.cible, duree: x.duree,
			delaiEntree: arrondi(x.delaiEntree), traitement: arrondi(x.traitement), presentation: arrondi(x.presentation),
			trames: x.trames.map(arrondirTrame),
			...(trace ? { trace: decomposer(trace, x.debut, x.debut + x.duree) } : {})
		})),
		tramesApres: lu.trames.length,
		pireTrameApres: arrondi(Math.max(0, ...lu.trames.map((t) => t.duree))),
		blocageApres: arrondi(lu.trames.reduce((n, t) => n + t.blocage, 0)),
		// Images de 200 ms ou plus pendant le geste et l'attente qui suit (arrivée des données, nouvelle page) : hors
		// INP du geste, mais un geste suivant attendrait derrière elles.
		tramesLongues: lu.trames.filter((t) => t.duree >= 200).map((t) => ({
			...arrondirTrame(t),
			...(trace ? { trace: decomposer(trace, t.debut, t.debut + t.duree) } : {})
		}))
	};
	if (prep.navigation) {
		const n = lu.nav;
		const appui = pire?.debut ?? lu.interactions[0]?.debut ?? null;
		r.navigation = n?.change && appui !== null
			? { arrivee: n.arrivee, jusquauChangement: arrondi(n.change - appui), jusquaLaNouvellePage: arrondi(n.peint - appui) }
			: { arrivee: null, echec: 'pas de changement de page en 15 s' };
	}
	// Mesures écartées plutôt que comptées : page masquée (rien n'est peint ni mesuré), ou geste tombé à côté.
	if (lu.masquee) Object.assign(r, { duree: null, echec: 'page masquée pendant le geste' });
	else if (pire?.surCible === false) Object.assign(r, { duree: null, echec: `cible manquée (${pire.cible})` });
	return r;
}
const arrondirTrame = (t) => ({
	duree: arrondi(t.duree), blocage: arrondi(t.blocage), scripts: arrondi(t.scripts), forces: arrondi(t.forces),
	rendu: arrondi(t.rendu), stylesEtMiseEnPage: arrondi(t.stylesEtMiseEnPage),
	principaux: t.principaux.map((s) => ({ ...s, duree: arrondi(s.duree), forces: arrondi(s.forces) }))
});

async function attendreCarte(o) {
	for (let i = 0; i < 200; i++) {
		const pret = await o.evaluer(`!!document.querySelector('.salle__communes:not(.salle__communes--attente) path[data-c]') && !!window.__inp`);
		if (pret) return;
		await pause(100);
	}
	throw new Error('la carte ne s’est pas dessinée en 20 s');
}

async function scenario(cdp, base, chemin, tracer) {
	const o = await ouvrirOnglet(cdp);
	const resultats = [];
	try {
		const charge = o.evenement('Page.loadEventFired', 60000);
		await o.envoyer('Page.navigate', { url: base + chemin });
		await charge;
		await attendreCarte(o);
		await o.reseauAuRepos(800, 20000);
		await pause(1500); // fin de l'hydratation et des premiers calculs, processeur ralenti
		for (const g of GESTES) {
			try {
				resultats.push(await mesurerGeste(o, g, tracer));
			} catch (e) {
				resultats.push({ geste: g.nom, duree: null, echec: e.message.slice(0, 160) });
			}
		}
	} finally {
		await fermerOnglet(o);
	}
	return resultats;
}

// Part du processeur occupée sur toute la machine (tous les cœurs, tous les programmes) entre deux relevés.
// Sous Windows, le temps d'interruption est déjà compris dans le temps système : ne pas le compter deux fois.
const irq = (c) => (process.platform === 'win32' ? 0 : c.times.irq);
const releve = () => cpus().reduce((a, c) => ({ occupe: a.occupe + c.times.user + c.times.nice + c.times.sys + irq(c), total: a.total + c.times.user + c.times.nice + c.times.sys + irq(c) + c.times.idle }), { occupe: 0, total: 0 });
const part = (a, b) => Math.round(((b.occupe - a.occupe) / (b.total - a.total)) * 1000) / 10;
async function chargeMachine(ms = 3000) {
	const a = releve();
	await pause(ms);
	return part(a, releve());
}

// ---------------------------------------------------------------- résumé en Markdown
const SEUIL = 200; // ms, cible H2
const pire = (l) => l.reduce((a, b) => (!a || b.duree > a.duree ? b : a), null);
const nb = (x) => (x === null || x === undefined ? '—' : String(x));
function resume({ protocole, passages, trace }) {
	const pages = protocole.pages;
	const gestes = protocole.gestes;
	const L = [];
	L.push(`Chrome ${protocole.chrome.replace('Chrome/', '')}, fenêtre ${protocole.fenetre}, ${protocole.ecran.width} × ${protocole.ecran.height} px (densité ${protocole.ecran.deviceScaleFactor}), processeur ralenti ${protocole.ralentiProcesseur} fois, ${passages.length} passages ; site ${protocole.versionSite}.`);
	L.push(`Processeur de la machine occupé avant chaque passage : ${passages.map((p) => `${p.chargeMachineAvant} %`).join(', ')}${trace ? ` (passage tracé : ${trace.chargeMachineAvant} %)` : ''}.`);
	// INP par page
	L.push('', '### INP par page', '', '| Page | Passages (ms) | INP (médiane des passages) | Pire passage | Geste le plus lent | Nouvelle page affichée après (ms, médiane) | Machine occupée pendant la page |', '|---|---|---|---|---|---|---|');
	for (const chemin of pages) {
		const parPassage = passages.map((p) => p.pages[chemin] ?? []);
		const inp = parPassage.map((l) => Math.max(0, ...l.map((x) => x.duree ?? 0)));
		const lents = parPassage.map((l) => pire(l.filter((x) => typeof x.duree === 'number'))?.geste);
		const nav = parPassage.map((l) => l.find((x) => x.navigation)?.navigation?.jusquaLaNouvellePage).filter((x) => typeof x === 'number');
		L.push(`| ${chemin} | ${inp.join(' / ')} | **${arrondi(mediane(inp))}** | ${Math.max(...inp)} | ${[...new Set(lents)].join(' ; ')} | ${nav.length ? arrondi(mediane(nav)) : '—'} | ${passages.map((p) => `${p.chargePendant?.[chemin] ?? '—'} %`).join(' / ')} |`);
	}
	// Gestes
	for (const chemin of pages) {
		L.push('', `### ${chemin}`, '', '| Geste | Passages (ms) | Médiane | Pire |', '|---|---|---|---|');
		const parPassage = passages.map((p) => p.pages[chemin] ?? []);
		for (const g of gestes) {
			const vals = parPassage.map((l) => l.find((x) => x.geste === g));
			const txt = vals.map((v) => (!v ? '—' : v.echec ? `échec (${v.echec})` : v.duree === null ? '< 16' : String(v.duree)));
			const n = vals.map((v) => v?.duree).filter((x) => typeof x === 'number');
			const m = n.length ? arrondi(mediane(n)) : null;
			const p = n.length ? Math.max(...n) : null;
			L.push(`| ${g} | ${txt.join(' / ')} | ${m !== null && m > SEUIL ? `**${m}**` : nb(m)} | ${p !== null && p > SEUIL ? `**${p}**` : nb(p)} |`);
		}
	}
	// Décomposition des gestes au-delà du seuil
	L.push('', `### Gestes au-delà de ${SEUIL} ms : ce qui coûte`, '');
	L.push('Interaction la plus lente du geste, au passage où il est le plus lent. Délai d’entrée, traitement et présentation : entrée « event » ; scripts, styles et mise en page forcés, styles et mise en page de l’image : entrées « long-animation-frame » qui recouvrent l’interaction ; fil principal : passage tracé, même geste (temps propre de chaque famille d’événements, en ms).', '');
	L.push('| Page | Geste | Pire (ms) | Entrée / traitement / présentation | Scripts (LoAF) | Styles et mise en page forcés | Styles et mise en page de l’image | Principal script | Passage tracé : durée, script / styles / mise en page / rendu / autre / fil libre |', '|---|---|---|---|---|---|---|---|---|');
	let aucun = true;
	for (const chemin of pages) {
		for (const g of gestes) {
			const vals = passages.map((p) => (p.pages[chemin] ?? []).find((x) => x.geste === g)).filter((v) => typeof v?.duree === 'number');
			const v = pire(vals);
			if (!v || v.duree <= SEUIL) continue;
			aucun = false;
			const i = pire(v.interactions);
			const somme = (k) => arrondi(i.trames.reduce((n, t) => n + (t[k] ?? 0), 0));
			const principal = i.trames.flatMap((t) => t.principaux).sort((a, b) => b.duree - a.duree)[0];
			const tv = (trace?.pages[chemin] ?? []).find((x) => x.geste === g);
			const ti = tv ? pire(tv.interactions) : null;
			const d = ti?.trace;
			const tr = d ? `${ti.duree} : ${d.script} / ${d.styles} / ${d.miseEnPage} / ${d.rendu} / ${d.autre} / ${Math.max(0, d.fenetre - d.occupe)}` : '—';
			L.push(`| ${chemin} | ${g} | ${v.duree} | ${i.delaiEntree} / ${i.traitement} / ${i.presentation} | ${i.trames.length ? somme('scripts') : '—'} | ${i.trames.length ? somme('forces') : '—'} | ${i.trames.length ? somme('stylesEtMiseEnPage') : '—'} | ${principal ? `${principal.invocation} (${principal.source}, ${principal.duree} ms)` : '—'} | ${tr} |`);
		}
	}
	if (aucun) L.push(`| Aucun geste au-delà de ${SEUIL} ms | | | | | | | | |`);
	// Navigation : le clic est dans l'INP ; l'affichage de la nouvelle page et les longues images qui suivent n'y sont pas.
	L.push('', '### Clic sur une commune : affichage du territoire voisin (hors INP)', '');
	L.push('| Page | Arrivée | Clic (ms) | Nouvelle page affichée après (ms) | Plus longue image après le clic (ms) | Scripts de cette image |', '|---|---|---|---|---|---|');
	for (const chemin of pages) {
		const vals = passages.map((p) => (p.pages[chemin] ?? []).find((x) => x.navigation));
		const arrivees = [...new Set(vals.map((v) => v?.navigation?.arrivee).filter(Boolean))];
		const longue = vals.flatMap((v) => v?.tramesLongues ?? []).sort((a, b) => b.duree - a.duree)[0];
		L.push(`| ${chemin} | ${arrivees.join(', ') || '—'} | ${vals.map((v) => (v?.echec ? 'échec' : nb(v?.duree))).join(' / ')} | ${vals.map((v) => nb(v?.navigation?.jusquaLaNouvellePage)).join(' / ')} | ${vals.map((v) => nb(v?.pireTrameApres)).join(' / ')} | ${longue ? longue.principaux.map((s) => `${s.invocation} (${s.source}, ${s.duree} ms)`).join(' ; ') : '—'} |`);
	}
	return L.join('\n') + '\n';
}

// ---------------------------------------------------------------- exécution
if (ARGS.resumer) {
	// Régénère le résumé d'une mesure déjà faite : node scripts/mesurer-inp.mjs --resumer chemin/inp-carte-accueil.json
	const r = JSON.parse(readFileSync(ARGS.resumer, 'utf-8'));
	const md = resume(r);
	writeFileSync(join(resolve(ARGS.resumer, '..'), 'resume.md'), md);
	console.log(md);
	process.exit(0);
}
if (!existsSync(join(DOSSIER, 'index.html'))) throw new Error(`${DOSSIER} ne contient pas de site construit.`);
if (PORT === 4173 || PORT === 4174) throw new Error('Ports 4173 et 4174 réservés aux autres serveurs du projet.');
mkdirSync(SORTIE, { recursive: true });
const serveur = await servir(DOSSIER);
const base = `http://127.0.0.1:${serveur.address().port}`;
const { cdp, fermer } = await lancerChrome();
const version = await cdp.envoyer('Browser.getVersion');
let versionSite = null;
try {
	versionSite = JSON.parse(readFileSync(join(DOSSIER, '_app', 'version.json'), 'utf-8')).version;
} catch {}
console.log(`Site : ${DOSSIER} (version ${versionSite}), servi sur ${base}`);
console.log(`Chrome ${version.product}, fenêtre visible, ${ECRAN.width} × ${ECRAN.height}, processeur ralenti ${RALENTI} fois, ${PASSAGES} passages${TRACE ? ' + 1 passage tracé' : ''}`);

const passages = [];
let trace = null;
const nettoyer = async () => {
	await fermer().catch(() => {});
	serveur.close();
};
process.on('SIGINT', async () => {
	await nettoyer();
	process.exit(130);
});
try {
	for (let i = 0; i < PASSAGES + (TRACE ? 1 : 0); i++) {
		const estTrace = TRACE && i === PASSAGES;
		const charge = await chargeMachine();
		const p = { passage: estTrace ? 'trace' : i + 1, chargeMachineAvant: charge, chargePendant: {}, pages: {} };
		console.log(`\n${estTrace ? 'Passage tracé' : `Passage ${i + 1}`} (processeur de la machine occupé à ${charge} % avant le passage)`);
		for (const chemin of PAGES) {
			const avant = releve();
			p.pages[chemin] = await scenario(cdp, base, chemin, estTrace);
			p.chargePendant[chemin] = part(avant, releve()); // Chrome compris
			console.log(`  ${chemin} : processeur de la machine occupé à ${p.chargePendant[chemin]} % pendant la page, Chrome compris`);
			for (const r of p.pages[chemin]) console.log(`  ${chemin.padEnd(56)} ${r.geste.padEnd(40)} ${r.echec ? `échec : ${r.echec}` : r.duree === null ? '< 16 ms' : `${r.duree} ms`}${r.navigation?.jusquaLaNouvellePage ? ` (nouvelle page à ${r.navigation.jusquaLaNouvellePage} ms)` : ''}`);
		}
		if (estTrace) trace = p;
		else passages.push(p);
	}
} finally {
	await nettoyer();
}
const resultat = {
	protocole: {
		chrome: version.product, fenetre: 'visible', ecran: ECRAN, ralentiProcesseur: RALENTI, passages: PASSAGES,
		observateur: "PerformanceObserver 'event', durationThreshold 16 ; 'long-animation-frame'", pauseApresGeste: APRES_GESTE,
		survolAvantAppui: SURVOL, versionSite, dossier: DOSSIER, pages: PAGES, gestes: GESTES.map((g) => g.nom)
	},
	passages,
	trace
};
const fichier = join(SORTIE, 'inp-carte-accueil.json');
writeFileSync(fichier, JSON.stringify(resultat, null, 1) + '\n');
const md = resume(resultat);
writeFileSync(join(SORTIE, 'resume.md'), md);
console.log('\n' + md);
console.log(`Résultats bruts : ${fichier}\nRésumé : ${join(SORTIE, 'resume.md')}`);
