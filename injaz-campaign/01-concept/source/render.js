const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:3240,height:1350}});
for(const l of['en','ar']){await p.goto('file://'+__dirname+`/${l}.html`);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:`${__dirname}/../storyboard-${l}.png`})}await b.close()})()
