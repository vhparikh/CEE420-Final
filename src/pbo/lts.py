"""Level of Traffic Stress rules.

We reproduce DVRPC's published lookup (gis-lts-calc ``lts_lookup.csv``; see
docs/LTS_METHODOLOGY_DVRPC.md). It is used for three things:

1. Inferring LTS for network edges that have no DVRPC match (paths outside the
   DVRPC network, roads outside Mercer County in the routing buffer).
2. Validating our rule implementation against DVRPC's published values.
3. Choosing the *least intensive* facility that would bring a high-stress segment
   to the target LTS -> the hypothetical intervention type for that segment.
"""
from __future__ import annotations

FACILITIES = ["none", "signed_route", "sharrows", "bike_lane", "buffered", "protected", "trail"]

# Row key: (lane_band, speed_band, residential)
# lane_band: "1-3", "4-5", "6+"; speed_band: "<=25", "26-34", ">=35"
# Values in FACILITIES order (none, signed, sharrows, bike_lane, buffered, protected, trail)
_TABLE = {
    ("res", "<=25"): [1, 1, 1, 1, 1, 1, 1],
    ("res", ">25"): [2, 2, 2, 1, 1, 1, 1],
    ("1-3", "<=25"): [2, 2, 2, 1, 1, 1, 1],
    ("4-5", "<=25"): [3, 3, 3, 2, 2, 1, 1],
    ("1-3", "26-34"): [3, 3, 3, 2, 2, 1, 1],
    ("6+", "<=25"): [4, 4, 4, 3, 2, 2, 1],
    ("4-5", "26-34"): [4, 4, 4, 3, 2, 2, 1],
    ("6+", "26-34"): [4, 4, 4, 3, 2, 2, 1],
    ("1-3", ">=35"): [4, 4, 4, 3, 3, 2, 1],
    ("4-5", ">=35"): [4, 4, 4, 3, 3, 2, 1],
    ("6+", ">=35"): [4, 4, 4, 4, 3, 3, 1],
}

DVRPC_FACILITY_NAMES = {
    "No Facility": "none",
    "Sharrows": "sharrows",
    "Bike Lane": "bike_lane",
    "Buffered Bike Lane": "buffered",
    "Multi-use Trail / Off-Road": "trail",
    "Signed Bike Route": "signed_route",
    "Protected Bike Lane": "protected",
}


def _lane_band(lanes: float) -> str:
    if lanes <= 3:
        return "1-3"
    if lanes <= 5:
        return "4-5"
    return "6+"


def _speed_band(speed: float) -> str:
    if speed <= 25:
        return "<=25"
    if speed < 35:
        return "26-34"
    return ">=35"


def lts(lanes_per_direction: float, speed_mph: float, facility: str = "none", residential: bool = False) -> int:
    """DVRPC LTS for one link. ``lanes_per_direction`` follows DVRPC's ``numlanes``."""
    if facility not in FACILITIES:
        raise ValueError(f"unknown facility {facility!r}")
    col = FACILITIES.index(facility)
    if lanes_per_direction != lanes_per_direction or speed_mph != speed_mph:  # NaN guard
        raise ValueError("lanes and speed must be numbers (impute before calling)")
    if facility == "trail":
        return 1
    lanes_per_direction = max(1, lanes_per_direction)
    if residential and lanes_per_direction <= 2:
        return _TABLE[("res", "<=25" if speed_mph <= 25 else ">25")][col]
    return _TABLE[(_lane_band(lanes_per_direction), _speed_band(speed_mph))][col]


# Interventions considered, from least to most intensive. Each maps to a facility
# in the lookup table. "shared_use_path" is modelled as an off-road trail (LTS 1).
INTERVENTIONS = [
    ("bike_lane", "bike_lane"),
    ("buffered_bike_lane", "buffered"),
    ("protected_bike_lane", "protected"),
    ("shared_use_path", "trail"),
]


def minimal_intervention(lanes_per_direction: float, speed_mph: float, residential: bool,
                         target_lts: int = 2, existing_facility: str = "none") -> tuple[str, int]:
    """Least intensive intervention reaching ``target_lts`` under the DVRPC rules.

    Interventions that are not an upgrade over the existing facility are skipped.
    Returns (intervention_name, post_upgrade_lts).
    """
    order = FACILITIES.index(existing_facility) if existing_facility in FACILITIES else 0
    for name, fac in INTERVENTIONS:
        if FACILITIES.index(fac) <= order:
            continue
        post = lts(lanes_per_direction, speed_mph, fac, residential)
        if post <= target_lts:
            return name, post
    return "shared_use_path", 1
