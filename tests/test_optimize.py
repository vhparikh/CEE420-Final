import math

import pytest

from pbo import accessibility as acc
from pbo import candidates as cand
from pbo import synthetic as S
from pbo.optimize import Problem

OBJ = acc.Objective("dd", {"school": 1.0, "grocery": 1.0, "park": 1.0}, "test")


def make(rows, dest_nodes, origins=None, obj=OBJ):
    e = S.edges_frame(rows)
    d, o = S.places(dest_nodes, origins=origins)
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    c, ce = cand.build_corridors(e, set(m.node_ids[m.dest_idx]))
    return Problem(m, c, ce, obj, "km"), c, ce


def complementary(spur_m=400):
    """Two islands {0,1} and {4,5} joined only through node 2-3 by two high-stress
    edges with different names: each alone gives zero gain."""
    rows = [(0, 1, 100, 1, "A"), (4, 5, 100, 1, "B"),
            (1, 2, 300, 4, "Gap West"), (2, 3, 10, 1, "Tiny"), (3, 4, 300, 4, "Gap East"),
            (0, 6, spur_m, 3, "Spur")]  # spur to a lone destination at 6
    return make(rows, [0, 1, 4, 5, 6])


def test_corridor_chaining_and_breaks():
    # three consecutive high-stress edges of the same street, low-stress side street at node 2
    rows = [(0, 1, 100, 4, "Main"), (1, 2, 100, 4, "Main"), (2, 3, 100, 4, "Main"), (2, 9, 50, 1, "Side")]
    e = S.edges_frame(rows)
    c, ce = cand.build_corridors(e, set())
    # breaks at node 2 (touches low-stress edge) -> two corridors: (0-1-2) and (2-3)
    assert sorted(c.n_edges.tolist()) == [1, 2]
    assert set(c.street) == {"Main"}
    assert math.isclose(c.length_m.sum(), 300)


def test_name_change_breaks_corridor():
    e = S.edges_frame([(0, 1, 100, 4, "A"), (1, 2, 100, 4, "B")])
    c, _ = cand.build_corridors(e, set())
    assert len(c) == 2


def test_costs_and_crossing():
    e = S.edges_frame([(0, 1, 1000, 4, "Long"), (5, 6, 20, 4, "Short"), (1, 7, 10, 1, "x"), (6, 8, 10, 1, "y")])
    c, _ = cand.build_corridors(e, set())
    uc = cand.unit_costs()
    long_ = c[c.street == "Long"].iloc[0]
    assert math.isclose(long_.cost_medium, uc[long_.intervention]["medium"] * 1.0)
    short = c[c.street == "Short"].iloc[0]
    assert short.intervention == "crossing"
    assert short.cost_medium > uc["bike_lane"]["medium"] * 0.02  # includes crossing treatment


def test_budget_never_exceeded():
    for seed in range(15):
        e, d, o = S.random_instance(seed)
        m = acc.AccessModel(e, d, o, access_radius_m=0)
        c, ce = cand.build_corridors(e, set(m.node_ids[m.dest_idx]))
        pr = Problem(m, c, ce, OBJ, "km")
        for B in (0.0, 0.1, 0.4, 1.0):
            for s in ("path_greedy", "myopic_greedy", "shortest_gap"):
                r = pr.run(s, B)
                assert r.spent <= B + 1e-9
            r = pr.random(B, trials=5)
            assert r.spent <= B + 1e-9


def test_zero_budget_and_nothing_affordable():
    pr, c, _ = complementary()
    for s in ("path_greedy", "myopic_greedy", "shortest_gap"):
        r = pr.run(s, 0.0)
        assert r.selected == [] and math.isclose(r.value, pr.baseline)
    r = pr.milp(0.0)
    assert r.selected == []
    tiny = min(pr.cost) / 2
    assert pr.path_greedy(tiny).selected == []


def test_single_corridor_connects_two_components():
    pr, c, ce = make([(0, 1, 100, 1, "A"), (1, 2, 200, 4, "Gap"), (2, 3, 100, 1, "B")], [0, 3])
    assert math.isclose(pr.baseline, 0.0)
    r = pr.path_greedy(1.0)
    assert len(r.selected) == 1 and math.isclose(r.value, 1.0)


def test_complementary_corridors():
    pr, c, _ = complementary()
    B = 0.65  # both gap edges (0.6 km) but not the spur as well
    my = pr.myopic_greedy(B)
    pg = pr.path_greedy(B)
    bf = pr.brute_force(B)
    mi = pr.milp(B)
    # myopic sees zero gain for each gap edge alone and only picks the spur
    gap_ids = set(c[c.street.str.startswith("Gap")].corridor_id)
    assert not gap_ids <= set(my.selected)
    assert gap_ids <= set(pg.selected)
    assert math.isclose(pg.value, bf.value) and math.isclose(mi.value, bf.value)
    assert pg.value > my.value


def test_knapsack_safeguard():
    """A cheap high-ratio spur must not crowd out the more valuable two-corridor link
    under a tight budget (ratio greedy alone fails this case)."""
    pr, c, _ = complementary(spur_m=100)
    B = 0.65
    a, _ = pr._path_greedy_run(B, [], None)
    pg = pr.path_greedy(B)
    bf = pr.brute_force(B)
    assert a.value < bf.value               # plain ratio greedy is fooled
    assert math.isclose(pg.value, bf.value)  # safeguard recovers the optimum


def test_no_benefit_candidate_not_selected():
    # dead-end high-stress spur with no destination
    pr, c, _ = make([(0, 1, 100, 1, "A"), (1, 2, 100, 4, "Spur")], [0, 1])
    r = pr.path_greedy(10)
    assert r.selected == [] and math.isclose(r.value, pr.baseline)


def test_identical_results_when_obvious():
    pr, c, ce = make([(0, 1, 100, 1, "A"), (1, 2, 200, 4, "Gap"), (2, 3, 100, 1, "B")], [0, 3])
    vals = {s: pr.run(s, 1.0).value for s in ("path_greedy", "myopic_greedy", "shortest_gap")}
    vals["milp"] = pr.milp(1.0).value
    assert len({round(v, 12) for v in vals.values()}) == 1


@pytest.mark.parametrize("seed", range(8))
def test_milp_matches_brute_force(seed):
    e, d, o = S.random_instance(seed, n=4, p_high=0.6, n_dest=6, n_orig=4)
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    c, ce = cand.build_corridors(e, set(m.node_ids[m.dest_idx]))
    for obj in (OBJ, acc.Objective("od", {"school": 1.0, "park": 1.0, "grocery": 1.0})):
        pr = Problem(m, c, ce, obj, "km")
        if len(pr.cid) > 14:
            continue
        B = 0.25 * pr.cost.sum()
        bf = pr.brute_force(B, max_k=14)
        mi = pr.milp(B, time_limit=30)
        assert mi.spent <= B + 1e-9
        assert math.isclose(mi.value, bf.value, abs_tol=1e-9)
        assert pr.path_greedy(B).value <= bf.value + 1e-9


def test_random_reproducible():
    pr, _, _ = complementary()
    a = pr.random(0.5, trials=10, seed=3)
    b = pr.random(0.5, trials=10, seed=3)
    assert a.info["values"] == b.info["values"]


def test_value_monotone_in_selection():
    e, d, o = S.random_instance(5)
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    c, ce = cand.build_corridors(e, set(m.node_ids[m.dest_idx]))
    pr = Problem(m, c, ce, OBJ, "km")
    sel = []
    prev = pr.value(sel)
    for k in range(len(pr.cid)):
        sel.append(k)
        v = pr.value(sel)
        assert v >= prev - 1e-12
        prev = v


def test_problem_value_matches_access_model():
    e, d, o = S.random_instance(7)
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    c, ce = cand.build_corridors(e, set(m.node_ids[m.dest_idx]))
    pr = Problem(m, c, ce, OBJ, "km")
    r = pr.path_greedy(0.8)
    eids = ce[ce.corridor_id.isin(r.selected)].eid.tolist()
    assert math.isclose(r.value, m.connectivity(eids, OBJ))
