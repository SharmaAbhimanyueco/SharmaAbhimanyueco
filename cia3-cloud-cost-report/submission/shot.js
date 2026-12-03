const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); const p = await (await b.newContext({ viewport: { width: 1250, height: 600 } })).newPage();
 for (const [h, o] of [['aws_ev.html','fig3.png'],['az_ev.html','fig4.png']]) { await p.goto('file://' + process.cwd() + '/' + h); await p.screenshot({ path: o, fullPage: true }); }
 await b.close(); })();
