// Render selected timestamps to PNG for review:  node preview.js outdir 1.5 5 9.2 ...
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [out, ...times] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.READY);
  const dlg = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../build/audio/dialogue/dialogue.json')));
  await page.evaluate(d => window.setDialogue(d), dlg);
  for (const t of times) {
    const t0 = Date.now();
    const url = await page.evaluate(tt => { window.render(+tt); return document.getElementById('c').toDataURL('image/jpeg', .9); }, t);
    fs.writeFileSync(path.join(out, `t${(+t).toFixed(2).padStart(6, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
    console.log(t, Date.now() - t0, 'ms');
  }
  await browser.close();
})();
