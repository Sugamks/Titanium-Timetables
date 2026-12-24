from fastapi.testclient import TestClient


def _place(client: TestClient, school: dict, lesson_id: str, period_id: str, day_id: str | None = None, **extra):
    body = {
        "version_id": school["version_id"],
        "lesson_id": lesson_id,
        "day_id": day_id or school["day_id"],
        "period_id": period_id,
        "occurrence_index": extra.pop("occurrence_index", 0),
        **extra,
    }
    r = client.post("/v1/designer/allocations", json=body)
    assert r.status_code == 200, r.text
    return r.json()


def _grid(client: TestClient, school: dict):
    return client.get(f"/v1/designer/versions/{school['version_id']}").json()


def _cell(grid: dict, day_id: str, period_id: str):
    return [
        a
        for a in grid.get("allocations") or []
        if a.get("day_id") == day_id
        and a.get("period_id") == period_id
        and not a.get("block_offset")
    ]


def test_place_then_swap_odd_lane(client: TestClient, school: dict):
    day = school["day_ids"][0]
    pe = _place(client, school, school["pe_lesson_id"], school["period_1"], day_id=day, week_lane="WEEK_A")
    com = _place(client, school, school["com_lesson_id"], school["period_2"], day_id=day, week_lane="WEEK_A")

    swapped = _place(
        client,
        school,
        school["com_lesson_id"],
        school["period_1"],
        day_id=day,
        allocation_id=com["id"],
        swap_with_id=pe["id"],
        week_lane="WEEK_A",
    )
    assert swapped.get("swapped") is True

    grid = _grid(client, school)
    p1 = _cell(grid, day, school["period_1"])
    p2 = _cell(grid, day, school["period_2"])

    odd_p1 = [a for a in p1 if (a.get("week_code") or "ALL") in ("ALL", "WEEK_A")]
    odd_p2 = [a for a in p2 if (a.get("week_code") or "ALL") in ("ALL", "WEEK_A")]

    assert len(odd_p1) == 1, p1
    assert odd_p1[0]["lesson_id"] == school["com_lesson_id"]
    assert len(odd_p2) == 1, p2
    assert odd_p2[0]["lesson_id"] == school["pe_lesson_id"]


def test_swap_rejects_peer_not_in_drop_cell(client: TestClient, school: dict):
    day = school["day_ids"][1]
    pe = _place(
        client,
        school,
        school["pe_lesson_id"],
        school["period_1"],
        day_id=day,
        week_lane="WEEK_A",
        occurrence_index=1,
    )
    com = _place(
        client,
        school,
        school["com_lesson_id"],
        school["period_2"],
        day_id=day,
        week_lane="WEEK_A",
        occurrence_index=1,
    )
    r = client.post(
        "/v1/designer/allocations",
        json={
            "version_id": school["version_id"],
            "lesson_id": school["com_lesson_id"],
            "day_id": day,
            "period_id": school["period_2"],
            "allocation_id": com["id"],
            "swap_with_id": pe["id"],
            "week_lane": "WEEK_A",
            "occurrence_index": 1,
        },
    )
    assert r.status_code == 400
    assert "not in this period" in (r.json().get("detail") or "").lower()
