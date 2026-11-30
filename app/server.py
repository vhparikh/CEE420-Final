"""FastAPI backend for the Princeton Bike Network Optimizer dashboard.

Run:  uvicorn app.server:app --port 8000      (from the repository root)
Then open http://localhost:8000
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

try:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env")
except Exception:  # pragma: no cover
    pass

from pbo import accessibility as acc  # noqa: E402
from pbo import config, destinations as destmod, scenario  # noqa: E402

app = FastAPI(title="Princeton Bike Network Optimizer", version="1.0")
STATIC = Path(__file__).resolve().parent / "static"


class ScenarioParams(BaseModel):
    budget: float | None = None
    budget_unit: str | None = None
    objective: str | None = None
    strategy: str | None = None
    lts_threshold: int | None = None
    access_radius_m: float | None = None
    dest_weights: dict[str, float] | None = None


class ChatRequest(BaseModel):
    messages: list[dict] = Field(..., description="[{role: user|assistant, content: str}, ...]")


def E():
    return scenario.engine()


def _bad(exc: Exception):
    raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/meta")
def meta():
    return {
        "categories": destmod.CATEGORIES,
        "essential_categories": destmod.ESSENTIAL,
        "objectives": {k: v.to_dict() for k, v in acc.PRESET_OBJECTIVES.items()},
        "strategies": scenario.STRATEGIES,
        "budget_units": scenario.UNIT_LABEL,
        "defaults": scenario.DEFAULTS,
        "disclaimer": scenario.DISCLAIMER,
        "assistant_available": bool(os.environ.get("ANTHROPIC_API_KEY")),
    }


@app.get("/api/layers")
def layers(lts_threshold: int = 2):
    try:
        return JSONResponse(E().layers(lts_threshold, 150.0))
    except Exception as exc:
        _bad(exc)


@app.get("/api/summary")
def summary(lts_threshold: int = 2, access_radius_m: float = 150.0):
    return E().network_summary(lts_threshold, access_radius_m)


@app.post("/api/scenario")
def run_scenario(p: ScenarioParams):
    try:
        return E().run(p.model_dump(exclude_none=True), source="dashboard")
    except ValueError as exc:
        _bad(exc)


@app.get("/api/state")
def state():
    e = E()
    if e.current is None:
        e.run({}, source="default")
    return {"version": e.version, "scenario": e.current}


@app.get("/api/state/version")
def state_version():
    return {"version": E().version}


@app.post("/api/compare")
def compare(p: ScenarioParams):
    try:
        return E().compare(p.model_dump(exclude_none=True))
    except ValueError as exc:
        _bad(exc)


@app.post("/api/curve")
def curve(p: ScenarioParams):
    try:
        return E().curve(p.model_dump(exclude_none=True))
    except ValueError as exc:
        _bad(exc)


@app.get("/api/segment/{eid}")
def segment(eid: int):
    try:
        return E().segment(eid)
    except ValueError as exc:
        raise HTTPException(404, str(exc))


@app.get("/api/destinations")
def destinations(query: str | None = None, category: str | None = None):
    sel = E().current["selected"] if E().current else []
    return E().destination_accessibility(query, category, upgraded=sel)


@app.get("/api/experiments")
def experiments():
    path = config.RESULTS_DIR / "experiments.json"
    if not path.exists():
        raise HTTPException(404, "experiments not run yet (python scripts/run_experiments.py)")
    return json.loads(path.read_text())


@app.post("/api/chat")
def chat(req: ChatRequest):
    from pbo import assistant

    try:
        return assistant.chat(req.messages, E())
    except assistant.AssistantUnavailable as exc:
        raise HTTPException(503, str(exc))


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
