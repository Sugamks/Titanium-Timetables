from app.engine.occupancy import normalize_week_lane, other_week_lane, week_lanes


def test_normalize_week_lane_aliases():
    assert normalize_week_lane("A") == "WEEK_A"
    assert normalize_week_lane("week_b") == "WEEK_B"
    assert normalize_week_lane(None) == "ALL"
    assert normalize_week_lane("") == "ALL"
    assert normalize_week_lane("WEEK_A") == "WEEK_A"


def test_other_week_lane():
    assert other_week_lane("WEEK_A") == "WEEK_B"
    assert other_week_lane("WEEK_B") == "WEEK_A"
    assert other_week_lane("ALL") == "ALL"


def test_week_lanes_expansion():
    assert week_lanes("WEEK_A") == ["A"]
    assert week_lanes("WEEK_B") == ["B"]
    assert week_lanes("ALL") == ["A", "B"]
