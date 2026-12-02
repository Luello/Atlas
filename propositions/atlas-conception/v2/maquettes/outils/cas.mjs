import puppeteer from 'puppeteer-core';
const base = 'http://localhost:4175/propositions/atlas-conception/v2/maquettes/salle.html?';
const cas = [
  ['classe 0', 'd=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21013&l=d:21'],
  ['égal au seuil', 'd=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21308&l=d:21'],
  ['{nom}', 'd=explorer&t=population&q=evolution&c=evolution-annuelle-moyenne-de-la-population&s=21425&l=d:21'],
  ['zéro', 'd=explorer&t=services&q=soins&c=accessibilite-aux-medecins-generalistes&s=21382&l=d:21'],
  ['diagnostiquer tri', 'd=diagnostiquer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'],
  ['autre institution', 'd=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=e:242100410&l=d:21&pol=eau'],
];
const n = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
for (const [nom, q] of cas) {
  const p = await n.newPage(); const err = [];
  p.on('pageerror', (e) => err.push(e.message));
  await p.setViewport({ width: 1440, height: 900 });
  await p.goto(base + q, { waitUntil: 'networkidle0' });
  await new Promise((r) => setTimeout(r, 1500));
  const r = await p.evaluate(() => ({
    phrase: [...document.querySelectorAll('#contenu .phrase')].map((x) => x.textContent.trim()).slice(0, 1),
    titre: document.querySelector('#contenu h2')?.textContent,
    indispo: document.querySelector('#contenu .etat-indispo')?.textContent,
    legende: [...document.querySelectorAll('#legende [data-classe]')].map((x) => x.dataset.classe + ' ' + x.textContent.trim().replace(/\s+/g, ' ')).slice(0, 2),
    tableau: [...document.querySelectorAll('[data-zone="tableau"] tbody tr')].slice(0, 4).map((x) => x.textContent.trim().replace(/\s+/g, ' ')),
    meta: document.querySelector('.panneau__meta')?.textContent.trim().replace(/\s+/g, ' ')
  }));
  console.log('==', nom, JSON.stringify(r, null, 0), err);
  if (nom === 'classe 0') await p.screenshot({ path: 'classe0.png', clip: { x: 0, y: 0, width: 1440, height: 900 } });
  await p.close();
}
await n.close();
