import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.services.ttl_file import FORMAT, VERSION, assert_document, copy_document, open_document


def test_copy_plain_sqlite_becomes_ttl(tmp_path: Path | None = None):
    root = Path(tmp_path) if tmp_path else Path("c:/tmp-sched-ttl")
    root.mkdir(parents=True, exist_ok=True)
    src = root / "scheduling.db"
    dest = root / "saved.ttl"
    for path in (src, dest):
        if path.exists():
            path.unlink()
    conn = sqlite3.connect(src)
    conn.execute("CREATE TABLE teacher_note (name TEXT)")
    conn.execute("INSERT INTO teacher_note VALUES ('Ada')")
    conn.commit()
    conn.close()
    copy_document(src, dest)
    assert_document(dest)
    conn = sqlite3.connect(dest)
    note = conn.execute("SELECT name FROM teacher_note").fetchone()
    conn.close()
    assert note == ("Ada",)


def test_new_ttl_is_marked_and_copy_keeps_rows(tmp_path: Path | None = None):
    root = Path(tmp_path) if tmp_path else Path("c:/tmp-sched-ttl")
    root.mkdir(parents=True, exist_ok=True)
    src = root / "school.ttl"
    dest = root / "handoff.ttl"
    for path in (src, dest):
        if path.exists():
            path.unlink()
    opened = open_document(src)
    assert opened == src.resolve()
    assert_document(src)
    conn = sqlite3.connect(src)
    conn.execute("CREATE TABLE teacher_note (name TEXT)")
    conn.execute("INSERT INTO teacher_note VALUES ('Ada')")
    conn.commit()
    conn.close()
    copy_document(src, dest)
    assert_document(dest)
    conn = sqlite3.connect(dest)
    row = conn.execute("SELECT format, version FROM ttl_document").fetchone()
    note = conn.execute("SELECT name FROM teacher_note").fetchone()
    conn.close()
    assert row == (FORMAT, VERSION)
    assert note == ("Ada",)


def test_rejects_text_and_plain_sqlite(tmp_path: Path | None = None):
    root = Path(tmp_path) if tmp_path else Path("c:/tmp-sched-ttl")
    root.mkdir(parents=True, exist_ok=True)
    text = root / "notes.ttl"
    plain = root / "plain.ttl"
    bad_ext = root / "school.db"
    for path in (text, plain, bad_ext):
        if path.exists():
            path.unlink()
    text.write_text("not a timetable", encoding="utf-8")
    conn = sqlite3.connect(plain)
    conn.execute("CREATE TABLE other (id INTEGER)")
    conn.commit()
    conn.close()
    bad_ext = root / "school.db"
    try:
        assert_document(text)
        raise AssertionError("text file was accepted")
    except ValueError as exc:
        assert "timetable" in str(exc).lower()
    try:
        assert_document(plain)
        raise AssertionError("plain sqlite was accepted")
    except ValueError as exc:
        assert "timetable" in str(exc).lower()
    try:
        open_document(bad_ext)
        raise AssertionError("non-ttl extension was accepted")
    except ValueError as exc:
        assert ".ttl" in str(exc)


if __name__ == "__main__":
    test_new_ttl_is_marked_and_copy_keeps_rows()
    test_copy_plain_sqlite_becomes_ttl()
    test_rejects_text_and_plain_sqlite()
    print("ok")
