// usage: node render.js page.html outdir fps dur [t1,t2,... for preview]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
(async () => {
  const [page_, out, fps, dur, only] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const srv = spawn('python3', ['-m', 'http.server', '8765', '--bind', '127.0.0.1'], { cwd: __dirname, stdio: 'ignore' });
  await new Promise(r => setTimeout(r, 1200));
  const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
  page.on('console', m => console.log('console:', m.text()));
  page.on('pageerror', e => console.log('pageerror:', e.message));
  await page.goto(`http://127.0.0.1:8765/${page_}`);
  await page.waitForFunction('window.ready === true', null, { timeout: 60000 });
  const times = only ? only.split(',').map(Number) : Array.from({ length: Math.round(fps * dur) }, (_, i) => i / fps);
  let n = 0;
  for (const t of times) {
    await page.evaluate(t => window.renderAt(t), t);
    await page.screenshot({ path: `${out}/f${String(n++).padStart(4, '0')}.png`, clip: { x: 0, y: 0, width: 1920, height: 1080 } });
  }
  await browser.close(); srv.kill();
  console.log('frames', n);
})();
