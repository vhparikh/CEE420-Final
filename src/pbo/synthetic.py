"""Small synthetic networks with known structure, for tests and optimality checks."""
from __future__ import annotations

import numpy as np
import pandas as pd


def edges_frame(rows) -> pd.DataFrame:
    """rows: iterable of (u, v, length_m, lts[, name]). Returns an edges table with the
    columns the analysis code expects."""
    out = []
    for i, r in enumerate(rows):
        u, v, length, lts = r[:4]
        name = r[4] if len(r) > 4 else f"Street {i}"
        out.append({"eid": i, "u": u, "v": v, "length_m": float(length), "lts": int(lts), "name": name,
                    "hw": "tertiary", "is_path": False, "share_in_princeton": 1.0, "in_princeton": True,
                    "facility": "none", "lanes_dir": 1.0, "speed_mph": 30.0 if lts >= 3 else 25.0,
                    "residential": False, "lts_source": "synthetic"})
    return pd.DataFrame(out)


def places(dest_nodes, categories=None, origins=None):
    categories = categories or ["school"] * len(dest_nodes)
    dest = pd.DataFrame({"dest_id": [f"D{i}" for i in range(len(dest_nodes))], "name": [f"Dest {i}" for i in
                                                                                       range(len(dest_nodes))],
                         "category": categories, "node": dest_nodes})
    origins = origins or []
    orig = pd.DataFrame({"node": [o[0] for o in origins], "population": [float(o[1]) for o in origins]})
    if orig.empty:
        orig = pd.DataFrame({"node": pd.Series(dtype=int), "population": pd.Series(dtype=float)})
    return dest, orig


def random_instance(seed: int, n: int = 6, p_high: float = 0.35, n_dest: int = 6, n_orig: int = 5):
    """n x n grid; each edge high-stress (LTS 3/4) with prob p_high; unique street names so
    each high-stress edge is its own candidate corridor."""
    rng = np.random.default_rng(seed)
    rows = []
    node = lambda i, j: i * n + j  # noqa: E731
    for i in range(n):
        for j in range(n):
            for di, dj in ((0, 1), (1, 0)):
                ii, jj = i + di, j + dj
                if ii < n and jj < n:
                    lts = int(rng.choice([3, 4])) if rng.random() < p_high else int(rng.choice([1, 2]))
                    rows.append((node(i, j), node(ii, jj), float(rng.uniform(80, 400)), lts))
    edges = edges_frame(rows)
    allnodes = np.arange(n * n)
    dn = rng.choice(allnodes, size=n_dest, replace=False).tolist()
    cats = rng.choice(["school", "grocery", "park"], size=n_dest).tolist()
    on = rng.choice(allnodes, size=n_orig, replace=False)
    dest, orig = places(dn, cats, [(int(o), int(rng.integers(50, 500))) for o in on])
    return edges, dest, orig
