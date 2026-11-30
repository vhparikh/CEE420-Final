import pytest

from pbo import lts


def test_residential_cap():
    # residential streets never exceed LTS 2 (DVRPC rows 1-2), even at high modelled speed
    assert lts.lts(1, 25, "none", residential=True) == 1
    assert lts.lts(1, 45, "none", residential=True) == 2


def test_table_rows():
    assert lts.lts(1, 25, "none") == 2          # row 3
    assert lts.lts(1, 30, "none") == 3          # row 5
    assert lts.lts(1, 30, "bike_lane") == 2     # row 5 bike lane
    assert lts.lts(1, 40, "bike_lane") == 3     # row 9
    assert lts.lts(1, 40, "protected") == 2     # row 9
    assert lts.lts(2, 40, "buffered") == 3      # residential flag off, 2 lanes/dir -> 1-3 band
    assert lts.lts(6, 40, "bike_lane") == 4     # row 11
    assert lts.lts(6, 40, "trail") == 1


def test_sharrows_same_as_none():
    for spd in (20, 30, 40):
        assert lts.lts(1, spd, "sharrows") == lts.lts(1, spd, "none")


def test_nan_rejected():
    with pytest.raises(ValueError):
        lts.lts(float("nan"), 30)
    with pytest.raises(ValueError):
        lts.lts(1, 30, "rocket_lane")


def test_minimal_intervention():
    assert lts.minimal_intervention(1, 30, False) == ("bike_lane", 2)
    assert lts.minimal_intervention(1, 45, False) == ("protected_bike_lane", 2)
    assert lts.minimal_intervention(2, 30, False) == ("bike_lane", 2)
    assert lts.minimal_intervention(6, 45, False)[0] == "shared_use_path"
    # existing bike lane -> next step up
    name, post = lts.minimal_intervention(1, 40, False, existing_facility="bike_lane")
    assert name == "protected_bike_lane" and post == 2
    # stricter target
    assert lts.minimal_intervention(1, 30, False, target_lts=1) == ("protected_bike_lane", 1)
