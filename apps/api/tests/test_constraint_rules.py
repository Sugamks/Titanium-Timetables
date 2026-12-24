from types import SimpleNamespace

from app.engine.handlers import (
    ClassTeacherOnlyInPeriods,
    ForbidCategoryInPeriods,
    NotClassTeacherInPeriods,
    TeacherUnavailable,
    placement_blockers,
    placement_forbidden,
)


def _teacher(rid):
    return SimpleNamespace(resource=SimpleNamespace(id=rid, type="teacher"), role="required")


def _section(sid="s1", ct_rid="ct1"):
    return SimpleNamespace(
        id=sid,
        resource_id=f"sec-{sid}",
        class_teacher=SimpleNamespace(resource_id=ct_rid) if ct_rid else None,
    )


def _lesson(teachers, section, category="core"):
    return SimpleNamespace(
        id="l1",
        subject_id="sub",
        subject=SimpleNamespace(category=category),
        resources=[_teacher(t) for t in teachers],
        section_links=[SimpleNamespace(section=section)],
        section=section,
        group_links=[],
        student_group=None,
        student_group_id=None,
    )


def _rule(code, scope="section", scope_id="s1", severity="hard", **params):
    return SimpleNamespace(
        type_code=code,
        scope=scope,
        scope_id=scope_id,
        severity=severity,
        enabled=True,
        params=params,
        weight=100,
    )


def test_no_core_blocks_core_subject():
    section = _section()
    lesson = _lesson(["t1"], section, "core")
    rule = _rule("ForbidCategoryInPeriods", category="core", day_ids=["d1"], period_ids=["p1"])
    assert ForbidCategoryInPeriods().forbids_placement(rule, lesson, "d1", ["p1"])
    assert not ForbidCategoryInPeriods().forbids_placement(rule, lesson, "d2", ["p1"])
    lang = _lesson(["t1"], section, "language")
    assert not ForbidCategoryInPeriods().forbids_placement(rule, lang, "d1", ["p1"])


def test_class_teacher_only_rejects_other_staff():
    section = _section(ct_rid="ct1")
    other = _lesson(["t2"], section)
    own = _lesson(["ct1"], section)
    rule = _rule("ClassTeacherOnlyInPeriods", day_ids=["d1"], period_ids=["p1"])
    assert ClassTeacherOnlyInPeriods().forbids_placement(rule, other, "d1", ["p1"])
    assert not ClassTeacherOnlyInPeriods().forbids_placement(rule, own, "d1", ["p1"])


def test_not_class_teacher_rejects_class_teacher():
    section = _section(ct_rid="ct1")
    other = _lesson(["t2"], section)
    own = _lesson(["ct1"], section)
    rule = _rule("NotClassTeacherInPeriods", day_ids=["d1"], period_ids=["p1"])
    assert NotClassTeacherInPeriods().forbids_placement(rule, own, "d1", ["p1"])
    assert not NotClassTeacherInPeriods().forbids_placement(rule, other, "d1", ["p1"])


def test_slot_list_is_not_cartesian():
    section = _section()
    lesson = _lesson(["t1"], section, "core")
    rule = _rule(
        "ForbidCategoryInPeriods",
        category="core",
        slots=[{"day_id": "d1", "period_id": "p1"}],
        day_ids=[],
        period_ids=[],
    )
    h = ForbidCategoryInPeriods()
    assert h.forbids_placement(rule, lesson, "d1", ["p1"])
    assert not h.forbids_placement(rule, lesson, "d1", ["p2"])
    assert not h.forbids_placement(rule, lesson, "d2", ["p1"])


def test_teacher_unavailable_and_greedy_helper():
    section = _section()
    lesson = _lesson(["t1"], section)
    rule = _rule("TeacherUnavailable", scope="teacher", scope_id="t1", day_ids=["d1"], period_ids=["p2"])
    assert TeacherUnavailable().forbids_placement(rule, lesson, "d1", ["p2"])
    assert not TeacherUnavailable().forbids_placement(rule, lesson, "d1", ["p1"])
    assert placement_forbidden([rule], lesson, "d1", ["p2"])
    soft = _rule("TeacherUnavailable", scope="teacher", scope_id="t1", severity="soft", day_ids=["d1"], period_ids=["p2"])
    assert not placement_forbidden([soft], lesson, "d1", ["p2"])


def test_placement_blockers_name_the_rule():
    section = _section(ct_rid="ct1")
    core = _lesson(["t2"], section, "core")
    lang = _lesson(["t2"], section, "language")
    ct = _lesson(["ct1"], section)
    nocp = _rule("ForbidCategoryInPeriods", category="core", day_ids=["d1"], period_ids=["p1"])
    nosl = _rule("ForbidCategoryInPeriods", category="language", day_ids=["d1"], period_ids=["p1"])
    cton = _rule("ClassTeacherOnlyInPeriods", day_ids=["d1"], period_ids=["p1"])
    ncton = _rule("NotClassTeacherInPeriods", day_ids=["d1"], period_ids=["p1"])
    staff = _rule("TeacherUnavailable", scope="teacher", scope_id="t2", day_ids=["d1"], period_ids=["p1"])
    assert "No core (NOCP)" in placement_blockers([nocp], core, "d1", ["p1"])[0]
    assert "No language (NOSL)" in placement_blockers([nosl], lang, "d1", ["p1"])[0]
    assert "Class teacher only (CTON)" in placement_blockers([cton], core, "d1", ["p1"])[0]
    assert "Not class teacher (NCTON)" in placement_blockers([ncton], ct, "d1", ["p1"])[0]
    assert "Staff not available" in placement_blockers([staff], core, "d1", ["p1"])[0]
    assert placement_blockers([nocp], lang, "d1", ["p1"]) == []
