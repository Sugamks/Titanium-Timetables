from types import SimpleNamespace

from app.services.constraint_paint import class_constraint_copies


def test_class_constraint_copies_remap_scope_and_params():
    row = SimpleNamespace(
        type_code="ForbidCategoryInPeriods",
        severity="hard",
        weight=100,
        params={"category": "language", "slots": [{"day_id": "d1", "period_id": "p1"}]},
        enabled=True,
        timetable_id="tt1",
    )
    copies = class_constraint_copies([row], ["sec-b", "sec-c"])
    assert len(copies) == 2
    assert {c["scope_id"] for c in copies} == {"sec-b", "sec-c"}
    assert all(c["scope"] == "section" for c in copies)
    assert all(c["type_code"] == "ForbidCategoryInPeriods" for c in copies)
    assert copies[0]["params"]["category"] == "language"
    copies[0]["params"]["slots"].append({"day_id": "x"})
    assert len(row.params["slots"]) == 1


def test_class_constraint_copies_empty():
    assert class_constraint_copies([], ["sec-b"]) == []
