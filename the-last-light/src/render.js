// Render frames [a, b) to JPEG files:  node render.js outdir a b
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [out, a, b] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('pageerror', e => console.log('[pageerror]', e.message));
  await page.goto('file://' + path.resolve(__dirname, 'index.html'));
  await page.evaluate(() => window.READY);
  const dlg = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../build/audio/dialogue/dialogue.json')));
  await page.evaluate(d => window.setDialogue(d), dlg);
  for (let i = +a; i < +b; i++) {
    const f = path.join(out, `f${String(i).padStart(5, '0')}.jpg`);
    if (fs.existsSync(f)) continue;
    const url = await page.evaluate(k => window.frameJPEG(k, .94), i);
    fs.writeFileSync(f, Buffer.from(url.split(',')[1], 'base64'));
    if (i % 50 === 0) console.log('frame', i);
  }
  await browser.close();
})();
