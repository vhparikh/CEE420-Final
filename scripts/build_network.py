"""Build all processed data from data/raw/: network, destinations/origins, candidate
corridors and the 2017 plan matching.

Usage:  python scripts/build_network.py
"""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from pbo import candidates, config, destinations, master_plan, network  # noqa: E402


def main():
    t = time.time()
    _, _, stats = network.build()
    print("[network]", json.dumps({k: stats[k] for k in ("edges", "nodes", "lts_counts", "lts_source_counts")}))
    d, o = destinations.build()
    print(f"[destinations] {len(d)} destinations, {len(o)} populated census blocks "
          f"({int(o.population.sum())} residents)")
    c, ce = candidates.build()
    print(f"[candidates] {len(c)} corridors, {c.length_m.sum()/1000:.1f} km")
    m = master_plan.build()
    print(f"[master plan] {int(m.in_plan.sum())} corridors on 2017-plan alignments")
    src = config.RAW_DIR / "princeton_boundary.geojson"
    (config.PROCESSED_DIR / "princeton_boundary.geojson").write_text(src.read_text())
    print(f"done in {time.time()-t:.0f}s")


if __name__ == "__main__":
    main()
