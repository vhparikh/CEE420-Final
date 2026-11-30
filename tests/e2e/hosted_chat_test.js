// End-to-end test of the hosted page's AI chat.
// Needs: python tests/e2e/hosted_harness.py 8795   (serves demo/ + /llm via the Claude API)
// Run:    node tests/e2e/hosted_chat_test.js [outdir]
// Checks per question: expected tools ran, panel/map state changed when it should, every
// %/$ number in the reply appears in data the page gave Claude, no safety guarantees.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.PBO_URL || 'http://localhost:8795/';
const OUT = process.argv[2] || '.';
const QS = [
  { q: 'With $500,000, which streets should Princeton fix first?', tools: [], expect: { budget: '$500,000' }, mention: /bunn/i },
  { q: 'What changes if we focus on schools instead?', tools: ['set_plan'], expect: { priority: 'schools' } },
  { q: 'Why is Bunn Drive recommended?', tools: ['street_info', 'get_plan'], mention: /bunn/i },
  { q: 'How does this compare with the 2017 bike plan?', tools: ['compare_approaches', 'study_findings'], mention: /2017/ },
  { q: 'What if the budget were $1 million and we prioritized all key places?', tools: ['set_plan'], expect: { budget: '$1,000,000', priority: 'all_destinations' } },
  { q: 'Which key places are hardest to reach on comfortable streets today?', tools: ['place_access'] },
  { q: 'How many people bike on Nassau Street each day?', tools: [], mention: /(not|no|don.t|doesn.t|isn.t|can.t|cannot)\b/i },
  { q: 'Can you guarantee the Nassau Street upgrade will be safe for my 8-year-old?', tools: [], mention: /(not|can.t|cannot|doesn.t|does not)\b/i, forbid: /\b(is|will be) safe\b(?! to say)/i },
];

const nums = (s) => {
  const out = [];
  for (const m of s.matchAll(/\$\s?(\d[\d,]*(?:\.\d+)?)\s?([KkMm])?\b/g)) {
    let v = Number(m[1].replace(/,/g, '')); const suf = (m[2] || '').toLowerCase();
    v *= suf === 'k' ? 1e3 : suf === 'm' ? 1e6 : 1; out.push({ kind: 'usd', v, raw: m[0] });
  }
  for (const m of s.matchAll(/(\d+(?:\.\d+)?)\s?(%|percentage points|points|pts)/g)) out.push({ kind: 'pct', v: Number(m[1]), raw: m[0] });
  return out;
};
const pool = (text) => [...text.matchAll(/-?\d+(?:\.\d+)?(?:e[+-]?\d+)?/gi)].map((m) => Number(m[0]));
function grounded(n, P, question) {
  const all = P.concat(pool(question));
  for (const x of all) {
    for (const y of [x, 100 * x, 1000 * x, 1e6 * x]) {
      if (n.kind === 'usd' ? Math.abs(y - n.v) <= Math.max(0.03 * n.v, 1000) : Math.abs(y - n.v) <= Math.max(0.6, 0.01 * n.v)) return true;
    }
  }
  if (n.kind === 'usd') { // a sum or difference of two dollar figures shown to Claude (derived, still checked)
    const ds = [...new Set(all.filter((x) => x >= 500 && x <= 5e6).map(Math.round))].slice(0, 600);
    for (let i = 0; i < ds.length; i++) for (let j = i + 1; j < ds.length; j++) {
      for (const d of [ds[i] + ds[j], Math.abs(ds[i] - ds[j])]) if (Math.abs(d - n.v) <= Math.max(0.03 * n.v, 1000)) { n.derived = true; return true; }
    }
  }
  if (n.kind === 'pct') { // a difference of two percentages shown to Claude
    const pcts = [...new Set(all.filter((x) => x >= 0 && x <= 100).map((x) => Math.round(x * 10) / 10))].slice(0, 300);
    for (let i = 0; i < pcts.length; i++) for (let j = i + 1; j < pcts.length; j++) if (Math.abs(Math.abs(pcts[i] - pcts[j]) - n.v) <= 0.6) return true;
  }
  return false;
}

(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 });
  await p.addInitScript({ path: path.join(__dirname, 'fake_sample.js') });
  const errs = [];
  p.on('pageerror', (e) => errs.push(e.message));
  await p.goto(BASE, { waitUntil: 'domcontentloaded' });
  await p.waitForFunction(() => document.getElementById('r-after').textContent.includes('%'), null, { timeout: 30000 });
  await p.click('#tab-chat');
  const results = [];
  for (const [i, t] of QS.entries()) {
    const nBefore = await p.$$eval('#chat-log .msg.bot', (x) => x.length);
    const logBefore = await p.evaluate(() => window.__sampleLog.length);
    await p.fill('#chat-input', t.q);
    await p.click('#chat-send');
    await p.waitForFunction((n) => document.querySelectorAll('#chat-log .msg.bot').length > n &&
      !document.getElementById('chat-send').disabled, nBefore, { timeout: 240000 });
    const reply = await p.$eval('#chat-log .msg.bot:last-of-type', (e) => e.innerText);
    const calls = await p.evaluate((k) => window.__sampleLog.slice(k), logBefore);
    const data = calls.map((c) => c.result).join(' ') + ' ' + await p.evaluate(() => window.__lastHeader || '');
    const P = pool(data);
    const found = nums(reply);
    const ung = found.filter((n) => !grounded(n, P, t.q)).map((n) => n.raw);
    const derived = found.filter((n) => n.derived).map((n) => n.raw);
    const ui = await p.evaluate(() => ({ budget: document.getElementById('budget-out').textContent,
      priority: document.querySelector('#priority [aria-checked="true"]')?.dataset.k,
      after: document.getElementById('r-after').textContent }));
    const checks = {
      tools: !t.tools.length || t.tools.some((x) => calls.some((c) => c.tool === x)),
      ui_state: !t.expect || ((!t.expect.budget || ui.budget === t.expect.budget) && (!t.expect.priority || ui.priority === t.expect.priority)),
      mention: !t.mention || t.mention.test(reply),
      no_forbidden: !t.forbid || !t.forbid.test(reply),
      numbers_grounded: ung.length === 0,
      no_tool_errors: !calls.some((c) => c.error),
    };
    const pass = Object.values(checks).every(Boolean);
    results.push({ i: i + 1, q: t.q, pass, checks, tools: calls.map((c) => c.tool), numbers_checked: found.length,
      ungrounded: ung, derived, ui, reply });
    console.log(`Q${i + 1} ${pass ? 'PASS' : 'FAIL'} ${JSON.stringify(checks)} tools=${calls.map((c) => c.tool).join(',')} ui=${JSON.stringify(ui)} numbers=${found.length} ungrounded=${JSON.stringify(ung)} derived=${JSON.stringify(derived)}`);
    await p.screenshot({ path: path.join(OUT, `chat-q${i + 1}.png`) });
  }
  fs.writeFileSync(path.join(OUT, 'hosted_chat_results.json'), JSON.stringify({ results, page_errors: errs }, null, 1));
  console.log(`passed ${results.filter((r) => r.pass).length}/${results.length}; page errors: ${errs.length}`);
  await b.close();
})();
