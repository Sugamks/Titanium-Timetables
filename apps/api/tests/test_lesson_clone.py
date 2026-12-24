from types import SimpleNamespace

from app.services.lesson_clone import clone_decision, covering_section, existing_keys


def _les(subject, section, grid, extra_sections=None):
    sids = [section] + (extra_sections or [])
    return SimpleNamespace(
        id=f"{subject}-{section}-{grid}-{'-'.join(sids)}",
        subject_id=subject,
        section_id=section,
        time_grid_id=grid,
        section_links=[SimpleNamespace(section_id=sid, section=SimpleNamespace(id=sid)) for sid in sids],
    )


def test_covering_section_keeps_selected_template_only():
    maths_a = _les("maths", "A", "grid-1")
    maths_other = _les("maths", "A", "grid-2")
    social = _les("social", "A", "grid-1")
    other_class = _les("maths", "B", "grid-1")
    rows = [maths_a, maths_other, social, other_class]
    assert covering_section(rows, "A", "grid-1") == [maths_a, social]
    assert covering_section(rows, "A", None) == [maths_a, maths_other, social]


def test_existing_keys_do_not_block_same_subject_on_another_template():
    target_maths_other = _les("maths", "B", "grid-2")
    keys = existing_keys([target_maths_other], "B", "grid-1")
    assert ("maths", "grid-1") not in keys
    assert clone_decision(_les("maths", "A", "grid-1"), "B", keys, skip_existing=True) == "clone"


def test_skip_only_when_subject_already_on_same_template():
    keys = existing_keys([_les("social", "B", "grid-1")], "B", "grid-1")
    assert clone_decision(_les("social", "A", "grid-1"), "B", keys, skip_existing=True) == "update"
    assert clone_decision(_les("maths", "A", "grid-1"), "B", keys, skip_existing=True) == "clone"


def test_joined_cards_are_not_cloned():
    joined = _les("pe", "A", "grid-1", extra_sections=["B"])
    assert clone_decision(joined, "C", set(), skip_existing=True) == "joined"
