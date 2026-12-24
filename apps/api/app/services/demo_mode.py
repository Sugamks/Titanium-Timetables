"""Demo mode: fill a small school so a presenter can skip setup."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from sqlalchemy.orm import Session

from app import models
from app.seed import clear_all_imports, ensure_all_groups, seed_catalog
from app.services.school_catalog import add_class, add_teacher, add_year
from app.services.staff_profile import profile_path, read_profile, set_institution
from app.services.time_grids import create_grid, default_period_specs, weekday_list
from app.services.ttl_file import checkpoint_current, sqlite_path

DEMO_SCHOOL = "Demo School"
DEMO_YEAR = "2026-27"
DEMO_TEMPLATE = "Demo week"

# Each class takes each subject once. Ten teachers, three periods each.
SUBJECTS = (
    ("ENGLISH", "ENG", "core"),
    ("MATHS", "MAT", "core"),
    ("SCIENCE", "SCI", "core"),
    ("HINDI", "HIN", "language"),
    ("PHYSICAL EDUCATION", "PE", "physical"),
)
CLASSES = (("1", "A"), ("1", "B"), ("2", "A"), ("2", "B"), ("3", "A"), ("3", "B"))
# Two teachers per subject. Each covers three classes.
TEACHERS = (
    ("ANITA RAO", "ENGLISH", ("1A", "1B", "2A")),
    ("BHARAT SHAH", "ENGLISH", ("2B", "3A", "3B")),
    ("CHITRA NAIR", "MATHS", ("1A", "1B", "2A")),
    ("DEEPAK IYER", "MATHS", ("2B", "3A", "3B")),
    ("ESHA MENON", "SCIENCE", ("1A", "1B", "2A")),
    ("FARHAN ALI", "SCIENCE", ("2B", "3A", "3B")),
    ("GAURI PATEL", "HINDI", ("1A", "1B", "2A")),
    ("HARI DAS", "HINDI", ("2B", "3A", "3B")),
    ("ISHA KAPOOR", "PHYSICAL EDUCATION", ("1A", "1B", "2A")),
    ("JAY MEHTA", "PHYSICAL EDUCATION", ("2B", "3A", "3B")),
)
COLORS = ("#2563eb", "#dc2626", "#16a34a", "#ca8a04", "#7c3aed")


def _state_path() -> Path:
    return profile_path().parent / "demo_mode.json"


def _backup_path() -> Path | None:
    live = sqlite_path()
    if live is None:
        return None
    return live.with_name(live.stem + ".demo-backup.db")


def read_demo_state() -> dict:
    path = _state_path()
    empty = {"on": False, "previous_institution": "", "previous_profile": None}
    if not path.is_file():
        return empty
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return empty
    if not isinstance(data, dict):
        return empty
    profile = data.get("previous_profile")
    return {
        "on": bool(data.get("on")),
        "previous_institution": str(data.get("previous_institution") or ""),
        "previous_profile": profile if isinstance(profile, dict) else None,
    }


def demo_is_on() -> bool:
    return bool(read_demo_state().get("on"))


def _write_state(on: bool, previous_institution: str, previous_profile: dict | None = None) -> None:
    _state_path().write_text(
        json.dumps(
            {
                "on": on,
                "previous_institution": previous_institution,
                "previous_profile": previous_profile,
            }
        ),
        encoding="utf-8",
    )


def _restore_profile(state: dict) -> None:
    saved = state.get("previous_profile")
    path = profile_path()
    if isinstance(saved, dict) and saved.get("username"):
        path.write_text(json.dumps(saved), encoding="utf-8")
        return
    set_institution(state.get("previous_institution") or "")


def school_has_data(db: Session) -> bool:
    return bool(
        db.query(models.Teacher).first()
        or db.query(models.Section).first()
        or db.query(models.Subject).first()
        or db.query(models.Timetable).first()
    )


def _copy_sqlite(src: Path, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        dest.unlink()
    source = sqlite3.connect(src)
    target = sqlite3.connect(dest)
    try:
        source.execute("PRAGMA wal_checkpoint(TRUNCATE)")
        source.backup(target)
        target.commit()
    finally:
        target.close()
        source.close()


def _seed_demo(db: Session) -> str:
    seed_catalog(db)
    year = add_year(db, DEMO_YEAR, True, "26")
    grid = create_grid(
        db,
        name=DEMO_TEMPLATE,
        academic_year_id=year.id,
        days=weekday_list(),
        period_specs=default_period_specs(6),
    )
    timetable = models.Timetable(
        name=DEMO_TEMPLATE,
        time_grid_id=grid.id,
        academic_year_id=year.id,
        status="inactive",
        is_disabled=False,
        template_type="weekly",
    )
    db.add(timetable)
    db.flush()
    db.add(models.TimetableVersion(timetable_id=timetable.id, number=1, status="draft", label="Draft 1"))
    db.commit()

    subjects: dict[str, models.Subject] = {}
    for (name, short, category), color in zip(SUBJECTS, COLORS):
        row = models.Subject(name=name, short_name=short, color=color, category=category, is_active=True)
        db.add(row)
        db.flush()
        db.add(models.SubjectYear(subject_id=row.id, academic_year_id=year.id))
        subjects[name] = row
    db.commit()

    teachers: dict[str, models.Teacher] = {}
    for name, _subject, _classes in TEACHERS:
        teachers[name] = add_teacher(db, name)

    sections: dict[str, models.Section] = {}
    class_teachers = [teachers[name] for name, _s, _c in TEACHERS[:6]]
    for (grade, section), teacher in zip(CLASSES, class_teachers):
        row = add_class(db, grade, section, year.id, teacher.id, f"{grade}{section}")
        sections[f"{grade}{section}"] = row
    ensure_all_groups(db)

    week = db.query(models.WeekPattern).filter_by(code="ALL").first()
    for teacher_name, subject_name, class_codes in TEACHERS:
        teacher = teachers[teacher_name]
        subject = subjects[subject_name]
        for code in class_codes:
            section = sections[code]
            lesson = models.Lesson(
                subject_id=subject.id,
                section_id=section.id,
                time_grid_id=grid.id,
                week_pattern_id=week.id if week else None,
                duration_periods=1,
                frequency_per_week=1,
                lesson_type="theory",
            )
            db.add(lesson)
            db.flush()
            db.add(models.LessonSection(lesson_id=lesson.id, section_id=section.id))
            db.add(models.LessonResource(lesson_id=lesson.id, resource_id=teacher.resource_id, role="required"))
    db.commit()
    return year.id


def enable_demo(db: Session) -> dict:
    if demo_is_on():
        year = db.query(models.AcademicYear).filter_by(is_current=True).first()
        return {"on": True, "academic_year_id": year.id if year else None, "institution": DEMO_SCHOOL}

    live = sqlite_path()
    backup = _backup_path()
    if live is None or backup is None:
        raise ValueError("No timetable file is open")
    db.commit()
    checkpoint_current()
    _copy_sqlite(live, backup)

    previous_profile = read_profile()
    previous = (previous_profile.get("institution") or "").strip()
    try:
        clear_all_imports(db)
        db.expire_all()
        year_id = _seed_demo(db)
        # School name Demo School comes from demo_is_on(). Do not rewrite the staff profile.
        _write_state(True, previous, previous_profile if previous_profile.get("username") else None)
    except Exception:
        db.rollback()
        db.close()
        from app.database import engine

        engine.dispose()
        if backup.is_file():
            _copy_sqlite(backup, live)
        raise
    return {"on": True, "academic_year_id": year_id, "institution": DEMO_SCHOOL}


def disable_demo(db: Session) -> dict:
    state = read_demo_state()
    if not state.get("on"):
        return {"on": False, "academic_year_id": None, "institution": read_profile().get("institution") or None}

    live = sqlite_path()
    backup = _backup_path()
    db.commit()
    db.close()
    from app.database import engine

    engine.dispose()
    if live is not None and backup is not None and backup.is_file():
        _copy_sqlite(backup, live)
        backup.unlink(missing_ok=True)
    else:
        # No snapshot: leave an empty school rather than demo rows.
        from app.database import SessionLocal

        fresh = SessionLocal()
        try:
            clear_all_imports(fresh)
        finally:
            fresh.close()

    _restore_profile(state)
    previous = (read_profile().get("institution") or state.get("previous_institution") or "").strip()
    _write_state(False, "")
    return {"on": False, "academic_year_id": None, "institution": previous or None}
