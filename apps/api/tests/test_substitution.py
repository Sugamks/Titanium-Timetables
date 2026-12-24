from datetime import date, time
from types import SimpleNamespace

from app.services.substitution import (
    absence_window,
    absentees_for_template,
    exemption_active,
    period_in_window,
    teacher_teaches_on_day,
    week_bounds,
)


def test_morning_window_skips_afternoon_period():
    absence = SimpleNamespace(time_in=None, time_out=None, leave_for="morning")
    start, end = absence_window(absence)
    morning = SimpleNamespace(start_time=time(8, 0), end_time=time(8, 40), period_type="teaching")
    afternoon = SimpleNamespace(start_time=time(13, 0), end_time=time(13, 40), period_type="teaching")
    assert period_in_window(morning, start, end)
    assert not period_in_window(afternoon, start, end)


def test_custom_times_use_explicit_window():
    absence = SimpleNamespace(time_in=time(10, 0), time_out=time(12, 0), leave_for="custom")
    start, end = absence_window(absence)
    assert start == time(10, 0)
    assert end == time(12, 0)


def test_exemption_date_range():
    ex = SimpleNamespace(from_date=date(2026, 10, 1), to_date=date(2026, 10, 10))
    assert exemption_active(ex, date(2026, 10, 4))
    assert not exemption_active(ex, date(2026, 10, 20))


def test_week_bounds_monday():
    start, end = week_bounds(date(2026, 10, 7))
    assert start == date(2026, 10, 5)
    assert end == date(2026, 10, 11)


def _lesson_for(resource_id: str):
    return SimpleNamespace(
        resources=[
            SimpleNamespace(resource=SimpleNamespace(id=resource_id, type="teacher"), role="required"),
        ]
    )


def test_teacher_teaches_only_on_their_template_day():
    teacher = SimpleNamespace(id="t1", resource_id="r1")
    other = SimpleNamespace(id="t2", resource_id="r2")
    version = SimpleNamespace(
        allocations=[SimpleNamespace(day_id="mon", lesson=_lesson_for("r1"))]
    )
    assert teacher_teaches_on_day(version, teacher, "mon")
    assert not teacher_teaches_on_day(version, teacher, "tue")
    assert not teacher_teaches_on_day(version, other, "mon")
    assert not teacher_teaches_on_day(version, teacher, None)


def test_leave_hidden_when_staff_has_no_periods_on_template():
    on_template = {"teacher_id": "t1", "covers": []}
    other_template = {"teacher_id": "t2", "covers": []}
    already_seeded = {"teacher_id": "t3", "covers": [{"id": "c1"}]}
    teachers = {
        "t1": SimpleNamespace(id="t1", resource_id="r1"),
        "t2": SimpleNamespace(id="t2", resource_id="r2"),
        "t3": SimpleNamespace(id="t3", resource_id="r3"),
    }
    version = SimpleNamespace(
        allocations=[SimpleNamespace(day_id="mon", lesson=_lesson_for("r1"))]
    )
    visible = absentees_for_template(
        [on_template, other_template, already_seeded],
        version,
        teachers,
        "mon",
    )
    assert [row["teacher_id"] for row in visible] == ["t1", "t3"]


def test_attendance_absentee_stays_visible_without_periods():
    added = {"teacher_id": "t2", "source": "attendance", "covers": []}
    adhoc = {"teacher_id": "t4", "source": "adhoc", "covers": []}
    leave = {"teacher_id": "t2-leave", "source": "leave", "covers": []}
    teachers = {
        "t2": SimpleNamespace(id="t2", resource_id="r2"),
        "t4": SimpleNamespace(id="t4", resource_id="r4"),
        "t2-leave": SimpleNamespace(id="t2-leave", resource_id="r9"),
    }
    version = SimpleNamespace(allocations=[])
    visible = absentees_for_template([added, adhoc, leave], version, teachers, None)
    assert [row["teacher_id"] for row in visible] == ["t2", "t4"]


if __name__ == "__main__":
    test_morning_window_skips_afternoon_period()
    test_custom_times_use_explicit_window()
    test_exemption_date_range()
    test_week_bounds_monday()
    test_teacher_teaches_only_on_their_template_day()
    test_leave_hidden_when_staff_has_no_periods_on_template()
    test_attendance_absentee_stays_visible_without_periods()
    print("ok")
