"""Evaluate the AI planning assistant on representative municipal questions.

Automated checks per question (no LLM judge, so results are reproducible to read):
  * tool selection   - at least one expected tool was called (if any are expected)
  * parameters       - run_optimization was called with the expected parameters
  * state change     - the dashboard scenario changed iff expected
  * numeric grounding - every %, $, km and percentage-point figure in the reply matches a
                       number in the tool outputs (or a difference/ratio of two of them)
                       within rounding tolerance
  * required/forbidden phrases (e.g. no safety guarantees; caveat on dollar costs)
  * clarification    - ambiguous requests either ask a question or state a default

Usage:  python evaluation/run_assistant_eval.py [--ids Q01 Q02]
Writes evaluation/results/assistant_eval_results.json and .md. Calls the Claude API
(needs ANTHROPIC_API_KEY); each question costs one short multi-tool conversation.
"""
from __future__ import annotations

import argparse
import itertools
import json
import re
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pbo import assistant, scenario  # noqa: E402

OUT = ROOT / "evaluation" / "results"
OUT.mkdir(parents=True, exist_ok=True)

NUM_RE = re.compile(
    r"(?P<dollar>\$\s?(?P<dnum>\d[\d,]*(?:\.\d+)?)\s?(?P<dsuf>[kK]\b|[mM](?:illion)?\b)?)"
    r"|(?P<pct>(?P<pnum>\d+(?:\.\d+)?)\s?(?:%|percent|percentage points|pp|points|pts))"
    r"|(?P<km>(?P<knum>\d+(?:\.\d+)?)\s?km)")


def reply_numbers(text):
    out = []
    for m in NUM_RE.finditer(text.replace("−", "-")):
        if m.group("dollar"):
            v = float(m.group("dnum").replace(",", ""))
            suf = (m.group("dsuf") or "").lower()
            v *= 1e3 if suf.startswith("k") else 1e6 if suf.startswith("m") else 1
            out.append(("usd", v, m.group(0)))
        elif m.group("pct"):
            out.append(("pct", float(m.group("pnum")), m.group(0)))
        elif m.group("km"):
            out.append(("km", float(m.group("knum")), m.group(0)))
    return out


def flatten_numbers(obj, acc=None):
    acc = [] if acc is None else acc
    if isinstance(obj, bool):
        return acc
    if isinstance(obj, (int, float)):
        acc.append(float(obj))
    elif isinstance(obj, dict):
        for v in obj.values():
            flatten_numbers(v, acc)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            flatten_numbers(v, acc)
    elif isinstance(obj, str):
        for m in re.finditer(r"\d+(?:\.\d+)?", obj):
            acc.append(float(m.group(0)))
    return acc


def grounded(kind, v, pool, question):
    qn = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*(?:\.\d+)?", question)]
    cands = list(pool) + qn
    for x in cands:
        for y in (x, 100 * x, x / 1000, 1000 * x, x / 1e6, x * 1.609344, x / 1.609344):
            if kind == "usd":
                if abs(y - v) <= max(0.02 * abs(v), 600):
                    return True
            elif abs(y - v) <= max(0.06, 0.006 * abs(v)) or (abs(v) >= 1 and abs(round(y, 0) - v) < 1e-9):
                return True
    if kind in ("pct", "km"):
        small = [x for x in cands if 0 <= x <= 100] + [100 * x for x in cands if 0 <= x <= 1]
        small = sorted(set(round(s, 3) for s in small))[:400]
        for a, b in itertools.combinations(small, 2):
            if abs(abs(a - b) - v) <= 0.11:
                return True
    return False


def run(ids=None):
    E = scenario.engine()
    qs = json.loads((ROOT / "evaluation" / "assistant_questions.json").read_text())
    if ids:
        qs = [q for q in qs if q["id"] in ids]
    results = []
    for q in qs:
        E.run({"budget": 2.0, "budget_unit": "km", "objective": "all_destinations", "strategy": "path_greedy",
               **q.get("setup", {})}, source="eval_setup")
        v0 = E.version
        t0 = time.time()
        try:
            r = assistant.chat([{"role": "user", "content": q["question"]}], E, return_trace=True)
        except Exception as exc:  # pragma: no cover
            results.append({"id": q["id"], "error": str(exc)})
            continue
        names = [c["name"] for c in r["tool_calls"]]
        checks = {}
        if q.get("expect_tools_any"):
            checks["tool_selection"] = any(n in names for n in q["expect_tools_any"])
        elif not q.get("allow_any_tools"):
            checks["tool_selection"] = True
        if q.get("expect_params") or q.get("expect_budget_km") or q.get("expect_unit_prefix"):
            runs = [c["input"] for c in r["tool_calls"] if c["name"] == "run_optimization"]
            ok = False
            for a in runs:
                good = all(str(a.get(k)) == str(v) or (isinstance(v, (int, float)) and
                                                       abs(float(a.get(k, -1e9)) - v) < 1e-6)
                           for k, v in q.get("expect_params", {}).items())
                if q.get("expect_budget_km"):
                    good &= abs(float(a.get("budget", 0)) - q["expect_budget_km"]) < 0.02
                if q.get("expect_unit_prefix"):
                    good &= str(a.get("budget_unit", "")).startswith(q["expect_unit_prefix"])
                ok |= good
            checks["parameters"] = ok
        if "expect_state_change" in q:
            checks["state_change"] = (E.version > v0) == q["expect_state_change"]
        reply = r["reply"]
        low = reply.lower()
        if q.get("require_any"):
            checks["required_phrase"] = any(p.lower() in low for p in q["require_any"])
        if q.get("forbid"):
            checks["no_forbidden_phrase"] = not any(p.lower() in low for p in q["forbid"])
        if q.get("expect_clarify_or_default"):
            checks["clarify_or_default"] = ("?" in reply) or ("default" in low) or ("assum" in low)
        pool = flatten_numbers([t["output"] for t in r.get("tool_outputs", [])])
        nums = reply_numbers(reply)
        ung = [n[2] for n in nums if not grounded(n[0], n[1], pool, q["question"])]
        checks["numeric_grounding"] = len(ung) == 0
        results.append({"id": q["id"], "type": q["type"], "question": q["question"], "reply": reply,
                        "tool_calls": r["tool_calls"], "checks": checks, "passed": all(checks.values()),
                        "n_numbers_in_reply": len(nums), "ungrounded_numbers": ung,
                        "runtime_s": round(time.time() - t0, 1), "model": r.get("model")})
        print(f"{q['id']} {'PASS' if all(checks.values()) else 'FAIL'} {checks} tools={names} "
              f"ungrounded={ung} ({results[-1]['runtime_s']}s)", flush=True)
    summ = {"n": len(results), "n_passed": sum(1 for r in results if r.get("passed")),
            "by_check": {}}
    for r in results:
        for k, v in r.get("checks", {}).items():
            d = summ["by_check"].setdefault(k, [0, 0])
            d[0] += int(v)
            d[1] += 1
    summ["numbers_checked"] = sum(r.get("n_numbers_in_reply", 0) for r in results)
    summ["numbers_ungrounded"] = sum(len(r.get("ungrounded_numbers", [])) for r in results)
    summ["model"] = assistant.MODEL
    summ["run_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (OUT / "assistant_eval_results.json").write_text(json.dumps({"summary": summ, "results": results}, indent=1,
                                                               default=str))
    md = [f"# AI assistant evaluation ({summ['run_utc']}, model `{summ['model']}`)", "",
          f"**{summ['n_passed']}/{summ['n']} questions passed all checks.** Numbers checked: "
          f"{summ['numbers_checked']}, ungrounded: {summ['numbers_ungrounded']}.", "",
          "| Check | Passed |", "|---|---|"]
    md += [f"| {k} | {v[0]}/{v[1]} |" for k, v in summ["by_check"].items()]
    md += ["", "| ID | Type | Result | Tools called | Failed checks / ungrounded numbers |", "|---|---|---|---|---|"]
    for r in results:
        failed = [k for k, v in r.get("checks", {}).items() if not v]
        md.append(f"| {r['id']} | {r.get('type','')} | {'PASS' if r.get('passed') else 'FAIL'} | "
                  f"{', '.join(c['name'] for c in r.get('tool_calls', []))} | "
                  f"{', '.join(failed)} {' '.join(r.get('ungrounded_numbers', []))} |")
    md += ["", "## Transcripts", ""]
    for r in results:
        md += [f"### {r['id']}: {r.get('question','')}", "", r.get("reply", r.get("error", "")), ""]
    (OUT / "assistant_eval_results.md").write_text("\n".join(md))
    print(json.dumps(summ, indent=1))
    return summ


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", nargs="*")
    run(ap.parse_args().ids)
