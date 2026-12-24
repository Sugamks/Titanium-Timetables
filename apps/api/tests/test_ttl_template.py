from pathlib import Path

from app.services.ttl_file import file_stem, path_for_template


def test_saved_name_is_year_then_template():
    assert file_stem("Grade 1") == "Grade 1"
    assert file_stem('  Grade 1/A: "one"  ') == "Grade 1A one"
    assert path_for_template(Path("c:/tmp"), "Grade 1", "2026-27").name == "2026-27-Grade 1.ttl"
    assert path_for_template(Path("c:/tmp"), "test template 1", "2026-27").name == "2026-27-test template 1.ttl"
    try:
        file_stem("   ")
        raise AssertionError("blank name was accepted")
    except ValueError as exc:
        assert "name" in str(exc).lower()


def test_file_keeps_one_template_and_shared_catalog():
    import tempfile

    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    from app import models
    from app.database import Base
    from app.services.ttl_file import keep_only_template

    root = Path(tempfile.mkdtemp())
    path = root / "year.ttl"
    engine = create_engine(f"sqlite+pysqlite:///{path.resolve().as_posix()}")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    year = models.AcademicYear(name="2026-27")
    db.add(year)
    db.flush()
    first_grid = models.TimeGrid(name="Grade 1", academic_year_id=year.id)
    second_grid = models.TimeGrid(name="Grade 2", academic_year_id=year.id)
    db.add_all([first_grid, second_grid])
    db.flush()
    first = models.Timetable(name="Grade 1", time_grid_id=first_grid.id, academic_year_id=year.id)
    second = models.Timetable(name="Grade 2", time_grid_id=second_grid.id, academic_year_id=year.id)
    other_year = models.AcademicYear(name="2025-26")
    subject = models.Subject(name="MATHS")
    other_subject = models.Subject(name="ART")
    section_resource = models.Resource(type="section", name="GRADE 1A")
    other_section_resource = models.Resource(type="section", name="GRADE 9Z")
    teacher_resource = models.Resource(type="teacher", name="AGNES")
    other_teacher_resource = models.Resource(type="teacher", name="OTHER")
    db.add_all(
        [
            first,
            second,
            other_year,
            subject,
            other_subject,
            section_resource,
            other_section_resource,
            teacher_resource,
            other_teacher_resource,
        ]
    )
    db.flush()
    section = models.Section(
        resource_id=section_resource.id,
        academic_year_id=year.id,
        class_name="GRADE 1",
        section_name="A",
    )
    other_section = models.Section(
        resource_id=other_section_resource.id,
        academic_year_id=other_year.id,
        class_name="GRADE 9",
        section_name="Z",
    )
    teacher = models.Teacher(resource_id=teacher_resource.id)
    other_teacher = models.Teacher(resource_id=other_teacher_resource.id)
    db.add_all([section, other_section, teacher, other_teacher])
    db.flush()
    db.add(models.Lesson(subject_id=subject.id, section_id=section.id, time_grid_id=first_grid.id))
    db.add(models.Lesson(subject_id=other_subject.id, section_id=other_section.id, time_grid_id=second_grid.id))
    db.add(
        models.LessonResource(
            lesson_id=db.query(models.Lesson).filter_by(time_grid_id=first_grid.id).one().id,
            resource_id=teacher_resource.id,
        )
    )
    db.commit()
    keep_id = first.id
    db.close()
    engine.dispose()

    keep_only_template(path, keep_id)

    opened = create_engine(f"sqlite+pysqlite:///{path.resolve().as_posix()}")
    check = sessionmaker(bind=opened)()
    names = [row.name for row in check.query(models.Timetable).all()]
    grids = [row.name for row in check.query(models.TimeGrid).all()]
    lessons = check.query(models.Lesson).count()
    subjects = sorted(row.name for row in check.query(models.Subject).all())
    sections = [row.name for row in check.query(models.Resource).filter_by(type="section").all()]
    teachers = [row.name for row in check.query(models.Resource).filter_by(type="teacher").all()]
    years = [row.name for row in check.query(models.AcademicYear).all()]
    check.close()
    opened.dispose()
    assert names == ["Grade 1"]
    assert grids == ["Grade 1"]
    assert lessons == 1
    # Shared catalog (subjects / teachers / classes) stays; other template rows drop.
    assert "MATHS" in subjects
    assert "GRADE 1A" in sections
    assert "AGNES" in teachers
    assert "2026-27" in years
