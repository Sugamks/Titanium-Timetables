from app.engine.conflicts import classify_slot_hint, occupancy_clash
from app.engine.occupancy import STATE_PREFERRED, STATE_UNAVAILABLE, occupy_keys


def test_classify_slot_hint():
    assert classify_slot_hint(True, "available") == "blocked"
    assert classify_slot_hint(False, STATE_UNAVAILABLE) == "blocked"
    assert classify_slot_hint(False, STATE_PREFERRED) == "preferred"
    assert classify_slot_hint(False, "available") == "available"


def test_occupancy_clash_same_teacher():
    occupied = set(occupy_keys({"teacher:t1"}, "d1", ["p1"], ["A", "B"]))
    assert occupancy_clash(occupy_keys({"teacher:t1"}, "d1", ["p1"], ["A", "B"]), occupied)
    assert not occupancy_clash(occupy_keys({"teacher:t2"}, "d1", ["p1"], ["A", "B"]), occupied)
    assert not occupancy_clash(occupy_keys({"teacher:t1"}, "d1", ["p2"], ["A", "B"]), occupied)


if __name__ == "__main__":
    test_classify_slot_hint()
    test_occupancy_clash_same_teacher()
    print("ok")
