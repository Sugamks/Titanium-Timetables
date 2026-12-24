from datetime import datetime
from types import SimpleNamespace

from app.routers.publish import latest_live_version


def test_latest_live_version_picks_selected_template():
    t1 = SimpleNamespace(status="published", timetable_id="template-1", published_at=datetime(2026, 10, 1))
    t2 = SimpleNamespace(status="published", timetable_id="template-2", published_at=datetime(2026, 10, 11))
    assert latest_live_version([t1, t2]).timetable_id == "template-2"
    assert latest_live_version([t1, t2], timetable_id="template-1").timetable_id == "template-1"
    assert latest_live_version([t1, t2], timetable_id="missing") is None


def test_drafts_are_ignored():
    draft = SimpleNamespace(status="draft", timetable_id="t1", published_at=datetime(2026, 10, 12))
    saved = SimpleNamespace(status="saved", timetable_id="t1", published_at=datetime(2026, 10, 1))
    assert latest_live_version([draft, saved]).status == "saved"


if __name__ == "__main__":
    test_latest_live_version_picks_selected_template()
    test_drafts_are_ignored()
    print("ok")
