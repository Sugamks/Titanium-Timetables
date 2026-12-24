from app.services.day_times import as_times_map, day_payload


def test_as_times_map_parses_json_string_and_trims():
    raw = '{"p1": {"start_time": "08:30:00", "end_time": "09:10:00"}}'
    assert as_times_map(raw) == {"p1": {"start_time": "08:30", "end_time": "09:10"}}


def test_as_times_map_empty():
    assert as_times_map(None) == {}
    assert as_times_map("") == {}


def test_day_payload_includes_custom_times():
    class Day:
        id = "d1"
        name = "Friday"
        weekday = 4
        sort_order = 4
        custom_times = {"p1": {"start_time": "08:30", "end_time": "09:10"}}

    out = day_payload(Day())
    assert out["name"] == "Friday"
    assert out["custom_times"]["p1"]["start_time"] == "08:30"
