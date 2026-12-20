const { chromium } = require('playwright');
const path = require('path');
const out = process.argv[2];
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1080 }, deviceScaleFactor: 1 });
  const src = 'file://' + path.resolve(__dirname + '/cover.html');
  for (const [k, f] of [['thailand','Thailand_2025'],['russia','Russia_2026'],['egypt','Egypt_2026'],['japan','Japan_2027']]) {
    await p.goto(src + '#' + k); await p.reload();
    await p.waitForSelector('body[data-ready="1"]'); await p.waitForTimeout(400);
    const fam = await p.evaluate(() => [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family).join(','));
    await p.screenshot({ path: path.join(out, f + '.png') });
    console.log(f, fam);
  }
  // review sheet: circle-cropped, full size and tiny
  const imgs = ['Thailand_2025','Russia_2026','Egypt_2026','Japan_2027'].map(f => 'file://' + path.join(out, f + '.png'));
  await p.setViewportSize({ width: 1500, height: 700 });
  await p.setContent(`<body style="margin:0;background:#fff;font-family:sans-serif">
   <div style="display:flex;gap:30px;padding:30px">${imgs.map(s=>`<img src="${s}" style="width:460px;height:460px;border-radius:50%">`).join('')}</div>
   <div style="display:flex;gap:28px;padding:10px 30px">${imgs.map(s=>`<div style="text-align:center"><img src="${s}" style="width:66px;height:66px;border-radius:50%;outline:2px solid #ddd;outline-offset:3px"></div>`).join('')}</div>
   <div style="display:flex;gap:28px;padding:10px 30px;background:#000">${imgs.map(s=>`<img src="${s}" style="width:66px;height:66px;border-radius:50%;outline:2px solid #333;outline-offset:3px">`).join('')}</div></body>`);
  await p.waitForTimeout(500);
  await p.screenshot({ path: path.join(out, 'review.png') });
  await b.close();
})();
