import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.database import Base
from app.services.school_catalog import add_class, add_teacher, add_year, delete_teacher, nat_key


def _db(tmp_path: Path | None, name: str):
    root = Path(tmp_path) if tmp_path else Path("c:/tmp-sched-school")
    root.mkdir(parents=True, exist_ok=True)
    path = root / name
    if path.exists():
        path.unlink()
    engine = create_engine(f"sqlite+pysqlite:///{path.as_posix()}")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_school_adds_year_teacher_and_class(tmp_path: Path | None = None):
    db = _db(tmp_path, "add.sqlite")
    year = add_year(db, "2026-27")
    teacher = add_teacher(db, "Ada Lovelace", department="Maths")
    section = add_class(db, "Grade 1", "A", year.id, teacher.id)
    assert year.is_current is True
    assert year.name == "2026-27"
    assert year.short_name == "26"
    assert teacher.resource.name == "ADA LOVELACE"
    assert teacher.short_name == "AL"
    assert teacher.department == "MATHS"
    assert section.class_name == "GRADE 1"
    assert section.section_name == "A"
    assert section.short_name == "G1A"
    assert section.resource.name == "GRADE 1A"
    assert section.class_teacher_id == teacher.id
    try:
        delete_teacher(db, teacher.id)
        raise AssertionError("assigned teacher was deleted")
    except ValueError as exc:
        msg = str(exc).lower()
        assert "used" in msg or "class" in msg or "deactivate" in msg
    spare = add_teacher(db, "Grace Hopper")
    delete_teacher(db, spare.id)
    assert db.query(models.Teacher).filter_by(id=spare.id).count() == 0
    db.close()


def test_school_rejects_blank_and_duplicate_names(tmp_path: Path | None = None):
    db = _db(tmp_path, "dup.sqlite")
    try:
        add_teacher(db, "  ")
        raise AssertionError("blank teacher was accepted")
    except ValueError as exc:
        assert "name" in str(exc).lower()
    year = add_year(db, "2026-27")
    try:
        add_year(db, "2026 – 27")
        raise AssertionError("duplicate year was accepted")
    except ValueError as exc:
        assert "already" in str(exc).lower()
    add_teacher(db, "Ada Lovelace")
    try:
        add_teacher(db, "ada lovelace")
        raise AssertionError("duplicate teacher was accepted")
    except ValueError as exc:
        assert "already" in str(exc).lower()
    add_class(db, "Grade 1", "A", year.id)
    try:
        add_class(db, "Grade 1", "A", year.id)
        raise AssertionError("duplicate class was accepted")
    except ValueError as exc:
        assert "already" in str(exc).lower()
    db.close()


def test_year_short_uses_first_year(tmp_path: Path | None = None):
    db = _db(tmp_path, "year-short.sqlite")
    ranged = add_year(db, "2026-27")
    only_start = add_year(db, "2028", is_current=False)
    assert ranged.short_name == "26"
    assert only_start.short_name == "28"
    db.close()


def test_names_sort_ascending():
    names = ["Grade 10", "Grade 2", "2027-28", "2026-27", "Grade 1"]
    assert sorted(names, key=nat_key) == ["2026-27", "2027-28", "Grade 1", "Grade 2", "Grade 10"]


if __name__ == "__main__":
    test_school_adds_year_teacher_and_class()
    test_school_rejects_blank_and_duplicate_names()
    test_year_short_uses_first_year()
    test_names_sort_ascending()
    print("ok")
