from app.auth import map_privileges


def test_map_privileges_constructor():
    roles = map_privileges(["TIMETABLE.CREATE_TIMETABLE", "TIMETABLE.MODULE"])
    assert "constructor" in roles
    assert "viewer" in roles


def test_map_privileges_admin_includes_all():
    roles = map_privileges([], is_super_admin=True)
    assert "scheduler_admin" in roles
    assert "constructor" in roles


def test_map_privileges_empty_defaults_viewer():
    assert map_privileges([]) == ["viewer"]
