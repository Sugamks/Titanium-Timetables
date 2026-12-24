from datetime import time
from types import SimpleNamespace

from app.services.time_grids import periods_overlap_message, slot_overlap_message


def test_same_slot_is_rejected():
    msg = slot_overlap_message(
        [
            ("Period 1", time(8, 0), time(8, 40)),
            ("Period 2", time(8, 0), time(8, 40)),
        ]
    )
    assert msg and "same time slot" in msg


def test_overlap_is_rejected():
    msg = periods_overlap_message(
        [
            SimpleNamespace(name="Period 1", sort_order=1, start_time=time(8, 0), end_time=time(8, 50)),
            SimpleNamespace(name="Period 2", sort_order=2, start_time=time(8, 40), end_time=time(9, 20)),
        ]
    )
    assert msg and "overlaps" in msg


def test_adjacent_periods_are_ok():
    assert (
        periods_overlap_message(
            [
                SimpleNamespace(name="Period 1", sort_order=1, start_time=time(8, 0), end_time=time(8, 40)),
                SimpleNamespace(name="Period 2", sort_order=2, start_time=time(8, 40), end_time=time(9, 20)),
            ]
        )
        is None
    )
