from pathlib import Path

from app.services.ttl_file import FORMAT, VERSION, assert_document, checkpoint_current, current_path, open_document


def test_open_document_creates_marker(tmp_path: Path):
    path = tmp_path / "unit.ttl"
    opened = open_document(path)
    assert opened.is_file()
    assert_document(opened)


def test_checkpoint_current_no_crash():
    path = current_path()
    assert path is not None
    assert path.suffix.lower() == ".ttl"
    checkpoint_current()
    assert_document(path)


def test_document_marker_constants():
    assert FORMAT == "schd-ttl"
    assert VERSION == 1
