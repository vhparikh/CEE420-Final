// End-to-end test of the local-server app (uvicorn app.server:app --port 8000) with the new UI.
// Run: node tests/e2e/live_app_test.js [outdir]
const { chromium } = require('playwright');

(async () => {
  const out = process.argv[2] || '.';
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto(process.env.PBO_LIVE_URL || 'http://localhost:8000/', { waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => document.getElementById('r-after').textContent.includes('%'), null, { timeout: 60000 });
  console.log('initial', await p.textContent('#r-before'), '->', await p.textContent('#r-after'), await p.textContent('#budget-out'));
  await p.click('#priority button[data-k="essential_services"]');
  await p.waitForTimeout(3000);
  console.log('daily needs', await p.textContent('#r-after'), (await p.$$('.proj')).length, 'project rows shown');
  await p.click('#tab-chat');
  await p.fill('#chat-input', 'What if we had $1 million and focused on schools?');
  await p.click('#chat-send');
  await p.waitForFunction(() => document.querySelectorAll('#chat-log .msg.bot').length > 0 &&
    !document.getElementById('chat-send').disabled, null, { timeout: 180000 });
  await p.waitForTimeout(2000);
  const prio = await p.evaluate(() => document.querySelector('#priority [aria-checked="true"]').dataset.k);
  console.log('after chat:', await p.textContent('#budget-out'), prio, await p.textContent('#r-after'));
  console.log('reply:', (await p.$eval('#chat-log .msg.bot:last-of-type', (e) => e.innerText)).slice(0, 600));
  await p.screenshot({ path: `${out}/live-chat.png` });
  console.log('errors', JSON.stringify(errs.filter((e) => !e.includes('Expected value')).slice(0, 5)));
  await b.close();
})();
