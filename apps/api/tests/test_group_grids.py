from types import SimpleNamespace

from app.services.group_grids import band_on_grid, band_time_grid_ids, split_on_grid


def _band(*grids):
    members = [
        SimpleNamespace(lesson=SimpleNamespace(time_grid_id=gid))
        for gid in grids
    ]
    return SimpleNamespace(time_grid_id=None, members=members)


def test_band_stays_on_its_template_only():
    language = _band("grid-a")
    other = _band("grid-b")
    assert band_time_grid_ids(language) == ["grid-a"]
    assert band_on_grid(language, "grid-a") is True
    assert band_on_grid(language, "grid-b") is False
    assert band_on_grid(other, "grid-a") is False
    assert band_on_grid(language, None) is True


def test_split_uses_own_template_or_linked_lessons():
    owned = SimpleNamespace(id="g1", time_grid_id="grid-a")
    legacy = SimpleNamespace(id="g2", time_grid_id=None)
    unused = SimpleNamespace(id="g3", time_grid_id=None)
    linked = {"g2"}
    assert split_on_grid(owned, "grid-a", linked) is True
    assert split_on_grid(owned, "grid-b", linked) is False
    assert split_on_grid(legacy, "grid-a", linked) is True
    assert split_on_grid(unused, "grid-a", linked) is False
    assert split_on_grid(unused, None, linked) is True
