from types import SimpleNamespace

from app.engine.occupancy import (
    allocation_class_fields,
    duration_block,
    exclusive_tokens,
    occupy_keys,
    valid_starts,
    week_lanes,
)


def test_week_lanes():
    assert week_lanes("ALL") == ["A", "B"]
    assert week_lanes("WEEK_A") == ["A"]
    assert week_lanes("WEEK_B") == ["B"]


def test_duration_block():
    periods = [
        SimpleNamespace(id="p1", period_type="teaching", sort_order=1),
        SimpleNamespace(id="p2", period_type="teaching", sort_order=2),
        SimpleNamespace(id="p3", period_type="teaching", sort_order=3),
    ]
    block = duration_block(periods, "p2", 2)
    assert [p.id for p in block] == ["p2", "p3"]
    assert duration_block(periods, "p3", 2) is None
    assert [p.id for p in valid_starts(periods, 2)] == ["p1", "p2"]


def test_duration_does_not_span_breaks():
    periods = [
        SimpleNamespace(id="p1", period_type="teaching", sort_order=1),
        SimpleNamespace(id="p2", period_type="teaching", sort_order=2),
        SimpleNamespace(id="lunch", period_type="lunch_break", sort_order=3),
        SimpleNamespace(id="p3", period_type="teaching", sort_order=4),
        SimpleNamespace(id="p4", period_type="teaching", sort_order=5),
    ]
    assert duration_block(periods, "p2", 2) is None
    assert [p.id for p in duration_block(periods, "p3", 2)] == ["p3", "p4"]
    assert duration_block(periods, "lunch", 1) is None
    assert [p.id for p in valid_starts(periods, 2)] == ["p1", "p3"]


def _lesson(group=None, section=None, band=None):
    return SimpleNamespace(
        resources=[],
        section_links=[SimpleNamespace(section=section)] if section else [],
        group_links=[SimpleNamespace(group=group)] if group else [],
        band_links=[SimpleNamespace(band=band)] if band else [],
        student_group_id=None,
        student_group=None,
        section=section,
    )


def test_unbanded_language_splits_occupy_the_class():
    section = SimpleNamespace(id="s1", groups=[])
    kannada = _lesson(SimpleNamespace(id="kan", section_id="s1"), section)
    english = _lesson(SimpleNamespace(id="eng", section_id="s1"), section)
    a = exclusive_tokens(kannada)
    b = exclusive_tokens(english)
    assert "section-whole:s1" in a and "section-whole:s1" in b
    assert set(occupy_keys(a, "d", ["p"], ["A"])) & set(occupy_keys(b, "d", ["p"], ["A"]))


def test_banded_splits_can_run_in_parallel():
    band = SimpleNamespace(id="lang", name="LANGUAGE")
    french = _lesson(SimpleNamespace(id="ga", section_id="s1"), band=band)
    german = _lesson(SimpleNamespace(id="gb", section_id="s1"), band=band)
    a = exclusive_tokens(french)
    b = exclusive_tokens(german)
    assert "group:ga" in a and "group:gb" in b
    assert "section-whole:s1" not in a
    assert not (a & b)


def test_whole_class_conflicts_with_group():
    section = SimpleNamespace(id="s1", groups=[SimpleNamespace(id="ga", section_id="s1")])
    whole = _lesson(section=section)
    split = _lesson(SimpleNamespace(id="ga", section_id="s1"), band=SimpleNamespace(id="lang", name="LANGUAGE"))
    w = exclusive_tokens(whole, {"s1": section.groups})
    s = exclusive_tokens(split)
    assert "group:ga" in w
    assert "section-whole:s1" not in s
    assert set(occupy_keys(w, "d", ["p"], ["A"])) & set(occupy_keys(s, "d", ["p"], ["A"]))


def test_allocation_class_fields_lists_joined_sections():
    a = SimpleNamespace(id="2a", short_name="2A", resource=SimpleNamespace(name="2A"))
    b = SimpleNamespace(id="2b", short_name="2B", resource=SimpleNamespace(name="2B"))
    les = SimpleNamespace(
        section_id="2a",
        section=a,
        section_links=[SimpleNamespace(section=a), SimpleNamespace(section=b)],
    )
    fields = allocation_class_fields(les)
    assert fields["sections"] == ["2A", "2B"]
    assert fields["section_ids"] == ["2a", "2b"]
    assert fields["section"] == "2A, 2B"
