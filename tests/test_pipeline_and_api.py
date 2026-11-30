"""Integration tests on the real processed Princeton data (skipped if not built)."""
import math

import pytest

from conftest import needs_data


@needs_data
def test_processed_network_sane(engine):
    e = engine.edges
    assert e.eid.is_unique
    assert set(e.lts.unique()) <= {1, 2, 3, 4}
    assert e.length_m.gt(0).all()
    assert e.residential.dtype == bool
    assert (e[e.is_path].lts == 1).all()


@needs_data
def test_destinations_snapped(engine):
    d = engine.dest
    assert len(d) >= 50
    assert (d.node != -1).all()
    assert d.snap_m.max() <= 250
    assert d.dest_id.is_unique


@needs_data
def test_origins_population(engine):
    # census 2020 population of Princeton is 30,681
    assert int(engine.origins.population.sum()) == 30681


@needs_data
def test_scenario_budget_and_consistency(engine):
    r = engine.run({"budget": 1.5, "budget_unit": "km"}, set_current=False)
    assert r["spent"] <= 1.5 + 1e-9
    assert r["objective_metric"]["after"] >= r["objective_metric"]["before"]
    # metrics recomputed independently agree with the optimizer's value
    assert math.isclose(r["metrics_after"]["conn_all_destinations"], r["objective_metric"]["after"])
    rr = engine.run({"budget": 300000, "budget_unit": "usd_medium"}, set_current=False)
    assert rr["spent"] <= 300000 + 1e-6


@needs_data
@pytest.mark.parametrize("bad", [{"budget": -1}, {"budget_unit": "euros"}, {"strategy": "magic"},
                                 {"lts_threshold": 7}, {"objective": "nope"}, {"budget": float("nan")}])
def test_scenario_validation(engine, bad):
    with pytest.raises(ValueError):
        engine.run(bad, set_current=False)


@needs_data
def test_master_plan_strategy(engine):
    r = engine.run({"budget": 2, "strategy": "master_plan"}, set_current=False, detail=False)
    plan = engine.plan_matched()
    assert set(r["selected"]) <= set(plan[plan.in_plan].corridor_id)


@needs_data
def test_api_endpoints():
    from fastapi.testclient import TestClient

    from app.server import app

    cl = TestClient(app)
    meta = cl.get("/api/meta").json()
    assert "all_destinations" in meta["objectives"]
    v0 = cl.get("/api/state").json()["version"]
    r = cl.post("/api/scenario", json={"budget": 1.0, "budget_unit": "km"})
    assert r.status_code == 200 and r.json()["version"] == v0 + 1
    assert cl.get("/api/state/version").json()["version"] == v0 + 1
    assert cl.post("/api/scenario", json={"budget": -5}).status_code == 400
    seg = cl.get("/api/segment/0")
    assert seg.status_code == 200 and "lts" in seg.json()
    assert cl.get("/api/segment/99999999").status_code == 404
    cmp_ = cl.post("/api/compare", json={"budget": 1.0}).json()
    assert {x["strategy"] for x in cmp_} >= {"path_greedy", "master_plan", "shortest_gap"}


@needs_data
def test_assistant_tools_without_llm(engine):
    """The assistant's tools are deterministic and must work without an API key."""
    from pbo import assistant

    out, changed = assistant.execute_tool("run_optimization", {"budget": 2, "budget_unit": "km"}, engine)
    assert changed and out["budget_unit"] == "km" and out["budget_spent"] <= 2
    assert engine.current["source"] == "assistant"
    out, _ = assistant.execute_tool("get_current_scenario", {}, engine)
    assert out["scenario_id"] == engine.current["scenario_id"]
    out, _ = assistant.execute_tool("find_street", {"street_name": "Nassau"}, engine)
    assert out["found"]
    out, _ = assistant.execute_tool("explain_recommendation", {"street_name": "zzzz no street"}, engine)
    assert out["in_current_recommendation"] is False
    with pytest.raises(ValueError):
        assistant.execute_tool("run_optimization", {"budget": -3}, engine)
    for t in assistant.TOOLS:
        assert t["name"] and t["input_schema"]["type"] == "object"
