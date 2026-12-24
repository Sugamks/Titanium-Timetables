"""Repeat core mutations. Fail on flaky status / empty grid / crash."""

from fastapi.testclient import TestClient

ROUNDS = 8


def test_health_stable(client: TestClient):
    for _ in range(ROUNDS):
        r = client.get("/health")
        assert r.status_code == 200
        assert r.json()["ok"] is True


def test_place_move_flush_stable(client: TestClient, school: dict):
    version_id = school["version_id"]
    day_id = school["day_ids"][2]
    p1 = school["period_1"]
    p2 = school["period_2"]
    pe = school["pe_lesson_id"]

    placed = client.post(
        "/v1/designer/allocations",
        json={
            "version_id": version_id,
            "lesson_id": pe,
            "day_id": day_id,
            "period_id": p1,
            "occurrence_index": 3,
            "week_lane": "WEEK_A",
        },
    )
    assert placed.status_code == 200, placed.text
    aid = placed.json()["id"]

    for i in range(ROUNDS):
        target = p2 if i % 2 == 0 else p1
        moved = client.post(
            "/v1/designer/allocations",
            json={
                "version_id": version_id,
                "lesson_id": pe,
                "day_id": day_id,
                "period_id": target,
                "allocation_id": aid,
                "occurrence_index": 3,
                "week_lane": "WEEK_A",
            },
        )
        assert moved.status_code == 200, moved.text
        flush = client.post("/v1/document/flush")
        assert flush.status_code == 200, flush.text
        grid = client.get(f"/v1/designer/versions/{version_id}")
        assert grid.status_code == 200
        body = grid.json()
        assert body["version"]["status"] == "draft"
        hits = [
            a
            for a in body.get("allocations") or []
            if a.get("id") == aid and not a.get("block_offset")
        ]
        assert len(hits) == 1
        assert hits[0]["period_id"] == target
