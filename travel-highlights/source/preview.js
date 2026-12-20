// Builds the two collection previews:
//   Preview_Collection.png        – the four square covers side by side
//   Preview_Highlight_Circles.png – the covers as Instagram-style circular highlights
const { chromium } = require('playwright');
const fs = require('fs'), os = require('os'), path = require('path');
const dir = path.resolve(__dirname, '..');
const items = [['Thailand_2025', 'Thailand'], ['Russia_2026', 'Russia'], ['Egypt_2026', 'Egypt'], ['Japan_2027', 'Japan']]
  .map(([f, l]) => ({ src: 'file://' + path.join(dir, f + '.png'), label: l }));

const head = `<head><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500&family=Montserrat:wght@400;500&display=block" rel="stylesheet"></head>`;
const title = (t, sub) => `<div style="text-align:center;padding:56px 0 8px">
  <div style="font:500 30px 'Cormorant Garamond',serif;letter-spacing:.42em;text-indent:.42em;color:#F4EDE0">${t}</div>
  <div style="margin-top:14px;font:500 12px Montserrat,sans-serif;letter-spacing:.5em;text-indent:.5em;color:#D6B878">${sub}</div></div>`;

const collection = `<html>${head}<body style="margin:0;width:1880px;background:#0c0b0a">
  ${title('THE PASSPORT COLLECTION', 'FOUR EDITIONS · 2025 — 2027')}
  <div style="display:flex;justify-content:center;gap:28px;padding:40px 40px 64px">
    ${items.map(i => `<img src="${i.src}" style="width:420px;height:420px;display:block;box-shadow:0 24px 48px rgba(0,0,0,.6)">`).join('')}
  </div></body></html>`;

const profileRow = (bg, fg, ring, size) => `
  <div style="background:${bg};padding:30px 0 26px;display:flex;justify-content:center;gap:${Math.round(size * .34)}px">
   ${items.map(i => `<div style="text-align:center;color:${fg};font:400 ${Math.round(size * .17)}px -apple-system,'Helvetica Neue',Inter,sans-serif">
     <div style="width:${size}px;height:${size}px;border-radius:50%;padding:3px;border:1px solid ${ring};box-sizing:content-box">
       <img src="${i.src}" style="width:100%;height:100%;border-radius:50%;display:block"></div>
     <div style="margin-top:8px">${i.label}</div></div>`).join('')}
  </div>`;
const caption = t => `<div style="color:#8a847a;font:500 11px Montserrat,sans-serif;text-align:center;letter-spacing:.4em;text-indent:.4em;padding:26px 0 12px">${t}</div>`;

const circles = `<html>${head}<body style="margin:0;width:1880px;background:#0c0b0a">
  ${title('THE PASSPORT COLLECTION', 'INSTAGRAM HIGHLIGHT · CIRCULAR CROP TEST')}
  <div style="display:flex;justify-content:center;gap:36px;padding:40px 40px 20px">
   ${items.map(i => `<img src="${i.src}" style="width:410px;height:410px;border-radius:50%;display:block;box-shadow:0 0 0 1px rgba(255,255,255,.1)">`).join('')}
  </div>
  ${caption('ACTUAL PROFILE SIZE — LIGHT MODE')}
  ${profileRow('#ffffff', '#262626', '#dbdbdb', 77)}
  ${caption('ACTUAL PROFILE SIZE — DARK MODE')}
  ${profileRow('#000000', '#f5f5f5', '#363636', 77)}
  <div style="height:40px"></div></body></html>`;

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1880, height: 300 }, deviceScaleFactor: 2 });
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'pv-'));
  for (const [name, html] of [['Preview_Collection', collection], ['Preview_Highlight_Circles', circles]]) {
    const f = path.join(tmpDir, name + '.html');
    fs.writeFileSync(f, html);
    await p.goto('file://' + f);
    await p.evaluate(() => document.fonts.ready);
    await p.waitForTimeout(500);
    await p.screenshot({ path: path.join(dir, name + '.png'), fullPage: true });
  }
  await b.close();
})();
