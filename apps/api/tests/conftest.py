"""Isolate every pytest run on its own .ttl SQLite file."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

_TEST_ROOT = Path(tempfile.mkdtemp(prefix="sched-pytest-"))
_TEST_TTL = _TEST_ROOT / "ci.ttl"
os.environ["TTL_FILE"] = str(_TEST_TTL)
os.environ["SCHEDULING_DATA_DIR"] = str(_TEST_ROOT)
os.environ.setdefault("JWT_SECRET", "ci-test-jwt-secret")
os.environ.setdefault("SCHEDULING_SERVICE_KEY", "ci-test-service-key")

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="session")
def client():
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="session")
def school(client: TestClient):
    """Minimal year → template → class → two lessons for place/swap tests."""
    year = client.post("/v1/years", json={"name": "2026-27-CI", "is_current": True, "short_name": "CI"}).json()
    assert "id" in year, year

    teacher_a = client.post("/v1/teachers", json={"name": "Teacher Alpha", "short_name": "TA"}).json()
    teacher_b = client.post("/v1/teachers", json={"name": "Teacher Beta", "short_name": "TB"}).json()
    assert teacher_a.get("resource_id"), teacher_a
    assert teacher_b.get("resource_id"), teacher_b

    tt = client.post(
        "/v1/timetables",
        json={"name": "CI Template", "academic_year_id": year["id"], "period_count": 4},
    ).json()
    assert tt.get("id"), tt
    version_id = (tt.get("versions") or [{}])[0].get("id")
    if not version_id:
        versions = client.get(f"/v1/timetables/{tt['id']}").json()
        version_id = (versions.get("versions") or [{}])[0].get("id")
    assert version_id, tt

    pe = client.post(
        "/v1/subjects",
        json={"name": "Physical Education", "short_name": "PE", "academic_year_id": year["id"]},
    ).json()
    com = client.post(
        "/v1/subjects",
        json={"name": "Computer", "short_name": "COM", "academic_year_id": year["id"]},
    ).json()
    assert pe.get("id") and com.get("id"), (pe, com)

    section = client.post(
        "/v1/sections",
        json={
            "class_name": "GRADE 1",
            "section_name": "A",
            "academic_year_id": year["id"],
            "class_teacher_id": teacher_a["id"],
        },
    ).json()
    assert section.get("id"), section

    grid_id = tt.get("time_grid_id")
    les_pe = client.post(
        "/v1/lessons",
        json={
            "subject_id": pe["id"],
            "section_ids": [section["id"]],
            "time_grid_id": grid_id,
            "teacher_resource_id": teacher_a["resource_id"],
            "frequency_per_week": 2,
            "duration_periods": 1,
        },
    ).json()
    les_com = client.post(
        "/v1/lessons",
        json={
            "subject_id": com["id"],
            "section_ids": [section["id"]],
            "time_grid_id": grid_id,
            "teacher_resource_id": teacher_b["resource_id"],
            "frequency_per_week": 2,
            "duration_periods": 1,
        },
    ).json()
    assert les_pe.get("id") and les_com.get("id"), (les_pe, les_com)

    grid = client.get(f"/v1/designer/versions/{version_id}").json()
    days = [d for d in grid.get("days") or [] if d.get("id")]
    periods = [p for p in grid.get("periods") or [] if p.get("period_type") == "teaching" or p.get("id")]
    if not periods:
        periods = grid.get("periods") or []
    assert days and periods, grid

    teaching = [p for p in periods if (p.get("period_type") or "teaching") == "teaching"]
    if len(teaching) < 2:
        teaching = periods
    assert len(days) >= 3 and len(teaching) >= 2, (days, teaching)
    return {
        "year_id": year["id"],
        "timetable_id": tt["id"],
        "version_id": version_id,
        "time_grid_id": grid_id,
        "section_id": section["id"],
        "pe_lesson_id": les_pe["id"],
        "com_lesson_id": les_com["id"],
        "day_ids": [d["id"] for d in days],
        "day_id": days[0]["id"],
        "period_1": teaching[0]["id"],
        "period_2": teaching[1]["id"],
    }
