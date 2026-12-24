from fastapi.testclient import TestClient


def test_emoji_names_are_rejected(client: TestClient):
    year = client.post("/v1/years", json={"name": "2099-00-GUARD", "is_current": False, "short_name": "GD"}).json()
    teacher = client.post("/v1/teachers", json={"name": "Guard Teacher 😀", "short_name": "GT"})
    assert teacher.status_code == 400
    template = client.post("/v1/timetables", json={"name": "Main 🎉", "academic_year_id": year["id"], "period_count": 2})
    assert template.status_code == 400
    subject = client.post("/v1/subjects", json={"name": "Maths @ Home", "academic_year_id": year.get("id")})
    assert subject.status_code == 400


def test_same_period_slot_is_rejected(client: TestClient, school: dict):
    grid = client.get(f"/v1/designer/versions/{school['version_id']}").json()
    first = next(p for p in grid["periods"] if p["id"] == school["period_1"])
    second = school["period_2"]
    r = client.patch(
        f"/v1/periods/{second}",
        json={"start_time": first["start_time"], "end_time": first["end_time"]},
    )
    assert r.status_code == 400, r.text
    assert "overlap" in r.text.lower() or "same time" in r.text.lower()


def test_draft_or_unfinished_cannot_publish(client: TestClient):
    year = client.post("/v1/years", json={"name": "2099-01-GUARD", "is_current": False, "short_name": "G2"}).json()
    tt = client.post(
        "/v1/timetables",
        json={"name": "Guard Template", "academic_year_id": year["id"], "period_count": 2},
    ).json()
    version_id = (tt.get("versions") or [{}])[0].get("id")
    unfinished = client.post(f"/v1/go-live/{version_id}")
    assert unfinished.status_code == 400
    client.patch(f"/v1/timetables/{tt['id']}", json={"status": "draft"})
    draft = client.post(f"/v1/go-live/{version_id}")
    assert draft.status_code == 400
    assert "draft" in draft.text.lower() or "unfinished" in draft.text.lower()
