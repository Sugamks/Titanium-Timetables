from pathlib import Path

from app.services.ttl_file import path_for_template


def test_saved_name_is_year_then_template(tmp_path: Path):
    path = path_for_template(tmp_path, "Morning", "2026-27")
    assert path.name == "2026-27-Morning.ttl"


def test_saved_file_keeps_catalog_and_drops_the_other_template(tmp_path: Path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app import models
    from app.database import Base
    from app.services.ttl_file import keep_only_template

    path = tmp_path / "library.ttl"
    tmp_path.mkdir(parents=True, exist_ok=True)
    engine = create_engine(f"sqlite+pysqlite:///{path.as_posix()}")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    year = models.AcademicYear(name="2026-27")
    session.add(year)
    session.flush()
    grid_a = models.TimeGrid(name="Morning", academic_year_id=year.id)
    grid_b = models.TimeGrid(name="Evening", academic_year_id=year.id)
    session.add_all([grid_a, grid_b])
    session.flush()

    def teacher(name: str) -> None:
        resource = models.Resource(type="teacher", name=name)
        session.add(resource)
        session.flush()
        session.add(models.Teacher(resource_id=resource.id))

    def section(name: str) -> models.Section:
        resource = models.Resource(type="section", name=name)
        session.add(resource)
        session.flush()
        row = models.Section(resource_id=resource.id, academic_year_id=year.id, class_name=name)
        session.add(row)
        session.flush()
        return row

    def subject(name: str) -> models.Subject:
        row = models.Subject(name=name)
        session.add(row)
        session.flush()
        return row

    teacher("Ada")
    teacher("Bea")
    class_a = section("1A")
    class_b = section("1B")
    math = subject("Math")
    art = subject("Art")
    morning = models.Timetable(name="Morning", time_grid_id=grid_a.id, academic_year_id=year.id)
    evening = models.Timetable(name="Evening", time_grid_id=grid_b.id, academic_year_id=year.id)
    session.add_all([morning, evening])
    session.flush()
    session.add(models.Lesson(subject_id=math.id, section_id=class_a.id, time_grid_id=grid_a.id))
    session.add(models.Lesson(subject_id=art.id, section_id=class_b.id, time_grid_id=grid_b.id))
    session.add(models.ConstraintInstance(type_code="gap", timetable_id=evening.id, severity="hard", weight=1, scope="global"))
    session.commit()
    keep_id = morning.id
    session.close()
    engine.dispose()

    keep_only_template(path, keep_id)
    check_engine = create_engine(f"sqlite+pysqlite:///{path.as_posix()}")
    check = sessionmaker(bind=check_engine)()
    try:
        assert check.query(models.Teacher).count() == 2
        assert check.query(models.Subject).count() == 2
        assert check.query(models.Section).count() == 2
        assert check.query(models.Timetable).count() == 1
        assert check.query(models.Timetable).one().name == "Morning"
        assert check.query(models.Lesson).count() == 1
        assert check.query(models.TimeGrid).count() == 1
        assert check.query(models.ConstraintInstance).count() == 0
    finally:
        check.close()
        check_engine.dispose()


if __name__ == "__main__":
    import tempfile

    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        test_saved_name_is_year_then_template(root)
        test_saved_file_keeps_catalog_and_drops_the_other_template(root / "keep")
    print("ok")
