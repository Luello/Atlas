import puppeteer from 'puppeteer-core';
const n = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await n.newPage();
await p.setViewport({ width: 1000, height: 760 });
for (const q of ['salle.html?d=acteurs&t=population&q=ages&c=indice-de-vieillissement&s=e:242101491&l=e:242101491&pol=mobilite', 'salle.html?d=diagnostiquer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491']) {
  await p.goto('http://localhost:4175/propositions/atlas-conception/v2/maquettes/' + q, { waitUntil: 'networkidle0' });
  await new Promise((r) => setTimeout(r, 2000));
  console.log(JSON.stringify(await p.evaluate(() => [...document.querySelector('.entete__contexte').children].filter((e) => e.getBoundingClientRect().width > 0).map((e) => [e.id || e.className, Math.round(e.getBoundingClientRect().width), e.textContent.trim().slice(0, 60)]))));
}
await n.close();
