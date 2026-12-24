from datetime import time
from types import SimpleNamespace

from app.services.time_grids import cascade_forward


def test_cascade_end_of_period_one_sets_period_two_start():
    p1 = SimpleNamespace(sort_order=1, start_time=time(8, 0), end_time=time(8, 50), period_type="teaching")
    p2 = SimpleNamespace(sort_order=2, start_time=time(8, 45), end_time=time(9, 25), period_type="teaching")
    p3 = SimpleNamespace(sort_order=3, start_time=time(9, 30), end_time=time(10, 10), period_type="teaching")
    cascade_forward([p1, p2, p3], 0)
    assert p2.start_time == time(8, 50)
    assert p2.end_time == time(9, 30)
    assert p3.start_time == time(9, 30)
    assert p3.end_time == time(10, 10)


def test_cascade_from_middle_does_not_rewrite_earlier_period():
    p1 = SimpleNamespace(sort_order=1, start_time=time(8, 0), end_time=time(8, 40), period_type="teaching")
    p2 = SimpleNamespace(sort_order=2, start_time=time(9, 0), end_time=time(9, 40), period_type="teaching")
    p3 = SimpleNamespace(sort_order=3, start_time=time(9, 45), end_time=time(10, 25), period_type="teaching")
    cascade_forward([p1, p2, p3], 1)
    assert p1.end_time == time(8, 40)
    assert p3.start_time == time(9, 40)
    assert p3.end_time == time(10, 20)
