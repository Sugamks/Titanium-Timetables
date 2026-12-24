from fastapi.testclient import TestClient


def test_health_ok(client: TestClient):
    r = client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body.get("ok") is True
    assert body.get("service") == "titanium-timetables"


def test_school_fixture_built(school: dict):
    assert school["version_id"]
    assert school["pe_lesson_id"] != school["com_lesson_id"]
    assert school["period_1"] != school["period_2"]


def test_version_grid_loads(client: TestClient, school: dict):
    r = client.get(f"/v1/designer/versions/{school['version_id']}")
    assert r.status_code == 200
    body = r.json()
    assert body["version"]["id"] == school["version_id"]
    assert body["version"]["status"] == "draft"
    assert len(body["days"]) >= 5
    assert len(body["periods"]) >= 1


def test_document_flush_keeps_draft(client: TestClient, school: dict):
    r = client.post("/v1/document/flush")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body.get("ok") is True
    grid = client.get(f"/v1/designer/versions/{school['version_id']}").json()
    assert grid["version"]["status"] == "draft"
