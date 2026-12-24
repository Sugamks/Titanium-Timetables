from types import SimpleNamespace

from app.services.template_grid import pick_time_grid_id


def test_pick_time_grid_id_uses_selected_template_not_first_year_grid():
    a = SimpleNamespace(id="t-a", time_grid_id="grid-a", academic_year_id="y1")
    b = SimpleNamespace(id="t-b", time_grid_id="grid-b", academic_year_id="y1")
    assert pick_time_grid_id([a, b], "t-b", "y1") == "grid-b"
    assert pick_time_grid_id([a, b], "missing", "y1") == "grid-a"
    assert pick_time_grid_id([a, b], None, "y1") == "grid-a"
