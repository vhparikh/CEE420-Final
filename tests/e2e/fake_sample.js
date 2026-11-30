// Injected before page scripts (Playwright addInitScript). Emulates the claude.ai viewer's
// `claude.use("sample")` for the hosted page: same call shape (input, {tools, onText, signal}),
// tools executed in the page, multi-round loop, one resolved {text}. Claude itself is reached
// through the harness's /llm endpoint (tests/e2e/hosted_harness.py).
(() => {
  const toApi = (input) => {
    const turns = typeof input === 'string' ? [{ role: 'user', content: input }] : input;
    const out = [];
    for (const t of turns) {
      const last = out[out.length - 1];
      if (last && last.role === t.role) last.content += '\n\n' + t.content;
      else out.push({ role: t.role, content: t.content });
    }
    return out;
  };
  window.__sampleLog = [];
  async function sample(input, opts = {}) {
    const messages = toApi(input);
    window.__lastHeader = messages[0].content;
    const tools = (opts.tools || []).map((t) => ({ name: t.name, description: t.description,
      input_schema: t.inputSchema || { type: 'object', properties: {} } }));
    let text = '';
    for (let round = 0; round < 6; round++) {
      if (opts.signal?.aborted) throw { code: 'cancelled', message: 'cancelled', text };
      const r = await fetch('/llm', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages, tools: round < 5 ? tools : [] }) });
      const j = await r.json();
      if (!r.ok) throw { code: 'upstream_error', message: j.error || 'llm error', text };
      const roundText = j.content.filter((b) => b.type === 'text').map((b) => b.text).join('');
      if (roundText.trim()) {
        const delta = (text ? '\n\n' : '') + roundText;
        text += delta;
        opts.onText?.({ text, delta });
      }
      const uses = j.content.filter((b) => b.type === 'tool_use');
      if (!uses.length) break;
      messages.push({ role: 'assistant', content: j.content });
      const results = [];
      for (const u of uses) {
        const tool = (opts.tools || []).find((t) => t.name === u.name);
        let content; let isErr = false;
        try {
          const v = await tool.execute(u.input || {}, { signal: opts.signal || new AbortController().signal });
          content = typeof v === 'string' ? v : JSON.stringify(v);
        } catch (e) { content = 'Error: ' + (e?.message || e); isErr = true; }
        window.__sampleLog.push({ tool: u.name, input: u.input, error: isErr, result: content.slice(0, 40000) });
        results.push({ type: 'tool_result', tool_use_id: u.id, content, is_error: isErr });
      }
      messages.push({ role: 'user', content: results });
    }
    if (!text.trim()) throw { code: 'empty_completion', message: 'no text' };
    return { text, truncated: false, modelTierApplied: 'default' };
  }
  sample.limits = async () => ({ maxPromptBytes: 262144, tools: { maxCount: 16 } });
  sample.json = async () => { throw { code: 'capability_removed', message: 'not emulated' }; };
  window.claude = { use: async (name) => (name === 'sample' ? sample : null) };
})();
