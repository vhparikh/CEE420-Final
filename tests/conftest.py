import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from pbo import config  # noqa: E402

HAVE_DATA = (config.PROCESSED_DIR / "network_edges.gpkg").exists() and \
    (config.PROCESSED_DIR / "corridors.csv").exists()
needs_data = pytest.mark.skipif(not HAVE_DATA, reason="processed data not built (scripts/build_network.py)")


@pytest.fixture(scope="session")
def engine():
    if not HAVE_DATA:
        pytest.skip("processed data not built")
    from pbo.scenario import ScenarioEngine

    return ScenarioEngine()
