import math

import numpy as np
import pytest

from pbo import accessibility as acc
from pbo import synthetic as S

ALL = acc.Objective("dd", {"school": 1.0, "park": 1.0}, "test")


def line_graph():
    """0-1-2-3-4 path; edge 1-2 high stress. Dests at 0, 1, 3, 4."""
    e = S.edges_frame([(0, 1, 100, 1), (1, 2, 100, 4), (2, 3, 100, 2), (3, 4, 100, 1)])
    d, o = S.places([0, 1, 3, 4], origins=[(0, 100), (4, 300)])
    return e, d, o


def test_components_and_pair_metric():
    e, d, o = line_graph()
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    labels = m.components(m.low_stress_mask())
    assert labels[m.node_index[0]] == labels[m.node_index[1]]
    assert labels[m.node_index[1]] != labels[m.node_index[2]]
    # two components with 2 destinations each: 2 connected pairs of 6
    assert math.isclose(m.connectivity(obj=ALL), 2 / 6)
    # upgrading the high-stress edge connects everything
    assert math.isclose(m.connectivity([1], obj=ALL), 1.0)


def test_unit_weight_formula_matches_definition():
    e, d, o = S.random_instance(3)
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    labels = m.components(m.low_stress_mask())
    comp = labels[m.dest_idx]
    n = len(comp)
    pairs = sum(comp[i] == comp[j] for i in range(n) for j in range(i + 1, n))
    obj = acc.Objective("dd", {c: 1.0 for c in set(d.category)})
    assert math.isclose(m.metric_from_labels(labels, obj), pairs / (n * (n - 1) / 2))


def test_od_metric():
    e, d, o = line_graph()
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    obj = acc.Objective("od", {"school": 1.0})
    # origin 0 (100 people) reaches dests at 0,1; origin 4 (300) reaches dests at 3,4
    assert math.isclose(m.connectivity(obj=obj), (100 * 2 + 300 * 2) / (400 * 4))


def test_isolated_destination():
    e = S.edges_frame([(0, 1, 100, 1), (1, 2, 100, 4)])
    d, o = S.places([0, 1, 2])
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    assert math.isclose(m.connectivity(obj=acc.Objective("dd", {"school": 1})), 1 / 3)


def test_zero_weight_objective_is_nan():
    e, d, o = line_graph()
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    assert np.isnan(m.connectivity(obj=acc.Objective("dd", {"library": 1.0})))


def test_threshold_changes_low_stress_set():
    e, d, o = line_graph()
    m = acc.AccessModel(e, d, o, access_radius_m=0, lts_threshold=1)
    # LTS 2 edge 2-3 is now high stress: components {0,1}, {2}, {3,4}
    assert math.isclose(m.connectivity(obj=ALL), 2 / 6)
    m4 = acc.AccessModel(e, d, o, access_radius_m=0, lts_threshold=4)
    assert math.isclose(m4.connectivity(obj=ALL), 1.0)


def test_detour_constraint():
    # square 0-1-2-3-0, direct edge 0-2 high stress (length 100); low-stress detour 0-1-2 = 400
    e = S.edges_frame([(0, 1, 200, 1), (1, 2, 200, 1), (0, 2, 100, 4), (2, 3, 50, 1)])
    d, o = S.places([0, 2])
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    obj = acc.Objective("dd", {"school": 1})
    assert math.isclose(m.connectivity(obj=obj), 1.0)          # same component
    assert math.isclose(m.detour_connectivity(obj=obj, detour_factor=1.5, slack_m=0), 0.0)  # 400 > 150
    assert math.isclose(m.detour_connectivity(obj=obj, detour_factor=5, slack_m=0), 1.0)


def test_category_coverage():
    e, d, o = line_graph()
    d.loc[d.index[-1], "category"] = "grocery"
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    cov = m.category_coverage(m.components(m.low_stress_mask()))
    assert math.isclose(cov["grocery"], 300 / 400)
    assert math.isclose(cov["school"], 1.0)


def test_underserved_weighting():
    e, d, o = line_graph()
    d["category"] = ["grocery", "grocery", "park", "park"]
    m = acc.AccessModel(e, d, o, access_radius_m=0)
    w = m.origin_weights(acc.PRESET_OBJECTIVES["underserved_essential"])
    # origin at node 4 has no essential service in its island -> weight x3
    assert list(w) == [100.0, 900.0]
