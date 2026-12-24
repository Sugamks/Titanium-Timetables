from types import SimpleNamespace

from app.engine.solver import lesson_on_version


def test_lessons_belong_to_template_grid_only():
    sec = SimpleNamespace(academic_year_id="y1")
    les = SimpleNamespace(
        time_grid_id="grid-a",
        section_links=[SimpleNamespace(section=sec)],
        section=sec,
    )
    assert lesson_on_version(les, "y1", "grid-a") is True
    assert lesson_on_version(les, "y1", "grid-b") is False


def test_grid_required():
    les = SimpleNamespace(time_grid_id="g1", section_links=[], section=None)
    assert lesson_on_version(les, None, "g1") is True
    assert lesson_on_version(les, None, "g2") is False
    assert lesson_on_version(les, "y1", None) is False
