import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import models
from app.auth import get_current_user
from app.database import Base
from app.services.audit import actor_label, record_audit
from app.services.staff_profile import read_profile, write_profile


def _use_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    os.environ["SCHEDULING_DATA_DIR"] = str(path)


def test_profile_roundtrip_keeps_name_off_the_timetable(tmp: Path | None = None):
    root = tmp or Path("c:/tmp-sched-profile")
    _use_dir(root)
    saved = write_profile(
        "Ada Lovelace",
        "ada",
        email="ada@school.edu",
        institution="River School",
        roles=["scheduler_admin", "constructor", "substitutor", "viewer"],
        can_construct=True,
    )
    assert saved["username"] == "ada"
    assert saved["institution"] == "River School"
    assert saved["email"] == "ada@school.edu"
    assert "erp_database" not in saved
    assert saved["can_construct"] is True
    assert "constructor" in saved["roles"]
    user = get_current_user(authorization=None, db=None)
    assert user["username"] == "ada"
    assert user["name"] == "Ada Lovelace"
    assert user["institution"] == "River School"
    assert user["email"] == "ada@school.edu"
    assert "erp_database" not in user

    path = root / "audit.sqlite"
    if path.exists():
        path.unlink()
    engine = create_engine(f"sqlite+pysqlite:///{path.as_posix()}")
    Base.metadata.create_all(engine)
    db = sessionmaker(bind=engine)()
    record_audit(
        db,
        {"name": "Ada Lovelace", "username": "ada", "email": "ada@school.edu"},
        entity="timetable",
        reason="save-ttl",
    )
    db.commit()
    row = db.query(models.ChangeEvent).one()
    assert row.actor == "ada"
    assert row.new_value.get("username") == "ada"
    assert "email" not in row.new_value
    assert "Ada Lovelace" not in (row.actor or "")
    blob = path.read_bytes()
    assert b"ada@school.edu" not in blob
    assert b"River School" not in blob


def test_blank_username_rejected(tmp: Path | None = None):
    _use_dir(tmp or Path("c:/tmp-sched-profile-blank"))
    try:
        write_profile("Ada", "  ")
    except ValueError as exc:
        assert "Username" in str(exc)
    else:
        raise AssertionError("blank username was accepted")


def test_actor_is_username_only():
    assert actor_label({"name": "Nayaz Ahmed", "username": "DAL01112610002"}) == "DAL01112610002"
    assert actor_label({"name": "Staff"}) == "Unknown"


if __name__ == "__main__":
    test_actor_is_username_only()
    test_blank_username_rejected()
    test_profile_roundtrip_keeps_name_off_the_timetable()
    print("ok")
