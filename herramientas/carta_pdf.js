// Exporta un HTML a PDF tamaño carta y guarda una vista previa PNG.
// Uso: node herramientas/carta_pdf.js entrada.html salida.pdf [vista.png]
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [, , html, pdf, png] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 816, height: 1056 }, deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(html), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const desborde = await p.evaluate(() => {
    const pg = document.querySelector('.page');
    return [...pg.querySelectorAll('*')].some(e => e.getBoundingClientRect().bottom > pg.getBoundingClientRect().bottom + 1);
  });
  if (desborde) console.log('AVISO: hay contenido que se sale de la página');
  await p.pdf({ path: path.resolve(pdf), format: 'Letter', printBackground: true, preferCSSPageSize: true });
  if (png) await (await p.$('.page')).screenshot({ path: path.resolve(png) });
  await b.close();
})();
