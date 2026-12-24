from types import SimpleNamespace

from app.engine.occupancy import lesson_section_ids


def test_section_ids_use_link_ids_even_when_section_is_missing():
    les = SimpleNamespace(
        section_id="b",
        section=SimpleNamespace(id="b"),
        section_links=[
            SimpleNamespace(section_id="b", section=SimpleNamespace(id="b")),
            SimpleNamespace(section_id="a", section=None),
            SimpleNamespace(section_id="c", section=None),
        ],
    )
    assert lesson_section_ids(les) == ["b", "a", "c"]


def test_section_ids_fall_back_to_primary_class():
    les = SimpleNamespace(section_id="b", section=SimpleNamespace(id="b"), section_links=[])
    assert lesson_section_ids(les) == ["b"]
