"""Local stand-in for the claude.ai host, used to test the hosted (static) dashboard end to end.

Serves demo/ (the hosted build) and a /llm endpoint. tests/e2e/fake_sample.js, injected into
the page, implements `claude.use("sample")` like the claude.ai viewer does: it sends the
conversation + the page's tool schemas to /llm, runs the tools Claude asks for *in the
page*, and loops until Claude answers. /llm makes one Messages API round with the real
Claude API (needs ANTHROPIC_API_KEY in .env).

Usage:  python tests/e2e/hosted_harness.py [port]      (default 8795)
"""
import json
import os
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except Exception:
    pass
import anthropic  # noqa: E402

MODEL = os.environ.get("PBO_HARNESS_MODEL", "claude-sonnet-5-5")  # stands in for the platform's default tier
client = anthropic.Anthropic()


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_POST(self):
        if self.path != "/llm":
            self.send_error(404)
            return
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        kw = dict(model=MODEL, max_tokens=8000, messages=body["messages"])
        if body.get("tools"):
            kw["tools"] = body["tools"]
        try:
            r = client.messages.create(**kw)
            out = {"stop_reason": r.stop_reason,
                   "content": [b.model_dump(exclude_none=True) for b in r.content if b.type in ("text", "tool_use")]}
            code = 200
        except anthropic.APIStatusError as exc:
            out, code = {"error": str(exc)}, 502
        data = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8795
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT / "demo"))).serve_forever()
