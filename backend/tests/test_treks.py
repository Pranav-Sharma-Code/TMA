from datetime import date, timedelta


def day(n):
    """Date n days from today, as text (so tests never go out of date)."""
    return str(date.today() + timedelta(days=n))


def test_invalid_trek_rejected(api, admin):
    code, _ = api.call("post", "/api/admin/treks", admin, name="X", location="Y", difficulty="Easy",
                       duration=1, slots=5, start_date=day(9), end_date=day(5))
    assert code == 400                       # end before start



def test_bad_status_transition_rejected(api, admin):
    _, t = api.call("post", "/api/admin/treks", admin, name="X", location="Y", difficulty="Easy",
                    duration=1, slots=5, start_date=day(5), end_date=day(6))
    assert api.call("post", f"/api/admin/treks/{t['id']}/status", admin, status="Completed")[0] == 400


def test_past_start_date_rejected(api, admin):
    code, data = api.call("post", "/api/admin/treks", admin, name="X", location="Y", difficulty="Easy",
                          duration=1, slots=5, start_date=day(-30), end_date=day(-29))
    assert code == 400 and "past" in data["error"]
