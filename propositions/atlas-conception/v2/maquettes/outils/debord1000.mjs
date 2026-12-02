import puppeteer from 'puppeteer-core';
const n = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true, args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const p = await n.newPage();
await p.setViewport({ width: 1000, height: 760, isMobile: false, hasTouch: false });
await p.goto('http://localhost:4175/propositions/atlas-conception/v2/maquettes/' + (process.argv[2] ?? 'salle.html?d=explorer&t=population&q=ages&c=indice-de-vieillissement&s=21425&l=e:242101491'), { waitUntil: 'networkidle0' });
await new Promise((r) => setTimeout(r, 2500));
console.log(JSON.stringify(await p.evaluate(() => {
  const res = []; const W = document.documentElement.clientWidth;
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect();
    if (r.right > 1001 && r.width > 0 && !el.closest('.maplibregl-canvas-container')) {
      const parentOver = el.parentElement && el.parentElement.getBoundingClientRect().right > 1001;
      res.push({ tag: el.tagName, id: el.id, cls: String(el.className).slice(0, 50), right: Math.round(r.right), w: Math.round(r.width), parentOver });
    }
  }
  return { W, innerWidth, n: res.length, first: res.filter((x) => !x.parentOver).slice(0, 15), top: res.slice(0, 12) };
}), null, 1));
await n.close();
