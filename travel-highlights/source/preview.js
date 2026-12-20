// Builds preview.png: the three covers in Instagram-style highlight circles.
const { chromium } = require('playwright');
const path = require('path');
const dir = path.resolve(__dirname, '..');
const items = [['Thailand_2025','Thailand'],['Russia_2026','Russia'],['Egypt_2026','Egypt']]
  .map(([f,l]) => ({ src: 'file://' + path.join(dir, f + '.png'), label: l }));
const row = (bg, fg, ring, size) => `
  <div style="background:${bg};padding:34px 0 30px;display:flex;justify-content:center;gap:${size*0.42}px">
   ${items.map(i => `<div style="text-align:center;color:${fg};font:500 ${Math.max(13,size*0.16)}px Inter,sans-serif">
     <div style="width:${size}px;height:${size}px;border-radius:50%;padding:4px;border:1.5px solid ${ring}">
       <img src="${i.src}" style="width:100%;height:100%;border-radius:50%;display:block"></div>
     <div style="margin-top:10px">${i.label}</div></div>`).join('')}
  </div>`;
const html = `<body style="margin:0;width:1500px;font-family:Inter,sans-serif;background:#0b0b0d">
  <div style="color:#d6b878;font:500 14px Montserrat,Inter;letter-spacing:.4em;padding:30px 0 0;text-align:center">THE PASSPORT COLLECTION · HIGHLIGHT CROP PREVIEW</div>
  <div style="display:flex;justify-content:center;gap:40px;padding:30px">
   ${items.map(i => `<div style="position:relative;width:440px;height:440px">
      <img src="${i.src}" style="width:440px;height:440px;border-radius:50%;display:block">
      <div style="position:absolute;inset:0;border-radius:50%;box-shadow:0 0 0 1px rgba(255,255,255,.12)"></div></div>`).join('')}
  </div>
  <div style="color:#888;font:12px Inter;text-align:center;letter-spacing:.2em;margin-bottom:6px">ACTUAL PROFILE SIZE — LIGHT MODE</div>
  ${row('#ffffff', '#262626', '#dbdbdb', 74)}
  <div style="color:#888;font:12px Inter;text-align:center;letter-spacing:.2em;margin:20px 0 6px">ACTUAL PROFILE SIZE — DARK MODE</div>
  ${row('#000000', '#f5f5f5', '#363636', 74)}
  <div style="height:24px"></div></body>`;
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1500, height: 900 }, deviceScaleFactor: 2 });
  const fs = require('fs'), os = require('os');
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'pv-')), 'preview.html');
  fs.writeFileSync(tmp, html);
  await p.goto('file://' + tmp); await p.waitForTimeout(600);
  await p.screenshot({ path: path.join(dir, 'Preview_Highlight_Circles.png'), fullPage: true });
  await b.close();
})();
