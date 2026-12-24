from fastapi.testclient import TestClient


def _loads(client: TestClient) -> dict[str, int]:
    lessons = client.get("/v1/lessons").json()
    loads: dict[str, int] = {}
    for lesson in lessons:
        freq = int(lesson.get("frequency_per_week") or 0) * int(lesson.get("duration_periods") or 1)
        for rid in lesson.get("teacher_resource_ids") or []:
            loads[rid] = loads.get(rid, 0) + freq
        rid = lesson.get("teacher_resource_id")
        if rid and rid not in (lesson.get("teacher_resource_ids") or []):
            loads[rid] = loads.get(rid, 0) + freq
    return loads


def test_demo_mode_fills_school_and_restores(client: TestClient):
    client.put(
        "/v1/profile",
        json={"name": "Original Staff", "username": "orig", "email": "orig@example.com", "institution": "Real School"},
    )
    before = client.get("/v1/catalog").json()
    before_classes = sorted(
        f"{s.get('class_name') or ''}{s.get('section_name') or ''}" for s in before.get("sections") or []
    )

    on = client.post("/v1/demo", json={"on": True, "confirm": True})
    assert on.status_code == 200, on.text
    assert on.json()["on"] is True
    assert client.get("/v1/demo").json()["on"] is True
    assert client.get("/health").json()["institution"] == "Demo School"
    me_on = client.get("/v1/me").json()
    assert me_on["name"] == "Original Staff"
    assert me_on["username"] == "orig"
    assert me_on["institution"] == "Real School"

    catalog = client.get("/v1/catalog").json()
    labels = sorted(
        (s.get("short_name") or f"{s.get('class_name')}{s.get('section_name')}") for s in catalog.get("sections") or []
    )
    assert labels == ["1A", "1B", "2A", "2B", "3A", "3B"]
    assert len(catalog.get("subjects") or []) == 5
    assert len(catalog.get("teachers") or []) == 10

    loads = _loads(client)
    assert loads
    assert max(loads.values()) <= 3

    off = client.post("/v1/demo", json={"on": False, "confirm": True})
    assert off.status_code == 200, off.text
    assert client.get("/v1/demo").json()["on"] is False

    after = client.get("/v1/catalog").json()
    after_classes = sorted(
        f"{s.get('class_name') or ''}{s.get('section_name') or ''}" for s in after.get("sections") or []
    )
    assert after_classes == before_classes
    me_off = client.get("/v1/me").json()
    assert me_off["name"] == "Original Staff"
    assert me_off["username"] == "orig"
    assert me_off["institution"] == "Real School"
