// Captures de la maquette v2 : attend que la carte MapLibre soit dessinée, puis photographie chaque état.
import puppeteer from 'puppeteer-core';
const base = 'http://localhost:4175/propositions/atlas-conception/v2/maquettes/';
const sortie = process.argv[2];
const etats = [
  ['salle-1440-explorer', 1440, 900, 'salle.html?d=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=d:21'],
  ['salle-1440-diagnostiquer', 1440, 900, 'salle.html?d=diagnostiquer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'],
  ['salle-1440-acteurs-institution', 1440, 900, 'salle.html?d=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=e:242101491&l=e:242101491&pol=mobilite'],
  ['salle-1440-acteurs-commune', 1440, 900, 'salle.html?d=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491&pol=eau'],
  ['salle-1000-explorer', 1000, 760, 'salle.html?d=explorer&t=cohesion&q=revenus&c=taux-de-pauvrete&s=21425&l=e:242101491'],
  ['salle-1000-diagnostiquer', 1000, 760, 'salle.html?d=diagnostiquer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'],
  ['salle-1000-acteurs-institution', 1000, 760, 'salle.html?d=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=e:242101491&l=e:242101491&pol=mobilite'],
  ['salle-375-diagnostiquer', 375, 812, 'salle.html?d=diagnostiquer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'],
  ['salle-375-acteurs-institution', 375, 812, 'salle.html?d=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=e:242101491&l=e:242101491&pol=mobilite'],
  ['salle-375-explorer', 375, 812, 'salle.html?d=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'],
  ['salle-1440-archi', 1440, 900, 'salle.html?d=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=d:21&archi=1'],
  ['architecture-1440', 1440, 900, 'architecture.html'],
  ['architecture-375', 375, 812, 'architecture.html'],
  ['architecture-1440-graphe', 1440, 900, 'architecture.html#CH-GRAPHE']
];
const navigateur = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true,
  args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const bilan = [];
for (const [nom, w, h, chemin] of process.argv[3] ? etats.filter((e) => e[0].includes(process.argv[3])) : etats) {
  const page = await navigateur.newPage();
  const erreurs = [];
  page.on('pageerror', (e) => erreurs.push(String(e.message).slice(0, 200)));
  page.on('console', (m) => { if (m.type() === 'error') erreurs.push(m.text().slice(0, 200)); });
  await page.setViewport({ width: w, height: h, deviceScaleFactor: 1, isMobile: w < 768, hasTouch: w < 768 });
  const t0 = Date.now();
  await page.goto(base + chemin, { waitUntil: 'networkidle0', timeout: 60000 });
  await page.waitForFunction('typeof carte === "undefined" || carte === null || (window.carte !== undefined && carte.loaded && carte.loaded())', { timeout: 30000 }).catch(() => erreurs.push('carte non chargée en 30 s'));
  await new Promise((r) => setTimeout(r, 1500));
  const mesures = await page.evaluate(() => ({ defilementPage: document.documentElement.scrollHeight > innerHeight + 1 || document.documentElement.scrollWidth > innerWidth + 1,
    hauteur: document.documentElement.scrollHeight, largeur: document.documentElement.scrollWidth }));
  await page.screenshot({ path: `${sortie}/${nom}.png` });
  bilan.push({ nom, ms: Date.now() - t0, ...mesures, erreurs });
  await page.close();
}
await navigateur.close();
console.log(JSON.stringify(bilan, null, 1));
