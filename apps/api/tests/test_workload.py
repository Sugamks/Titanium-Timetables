from types import SimpleNamespace

from app.services.workload import lessons_for_workload


def test_lessons_for_workload_keeps_selected_template_only():
    a = SimpleNamespace(time_grid_id="grid-a")
    b = SimpleNamespace(time_grid_id="grid-b")
    assert lessons_for_workload([a, b], "grid-a") == [a]
    assert lessons_for_workload([a, b], None) == [a, b]
