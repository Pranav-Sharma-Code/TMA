def test_invalid_trek_rejected(api, admin):
    code, _ = api.call("post", "/api/admin/treks", admin, name="X", location="Y", difficulty="Easy",
                       duration=1, slots=5, start_date="2026-12-05", end_date="2026-12-01")
    assert code == 400                       # end before start



def test_bad_status_transition_rejected(api, admin):
    _, t = api.call("post", "/api/admin/treks", admin, name="X", location="Y", difficulty="Easy",
                    duration=1, slots=5, start_date="2026-12-01", end_date="2026-12-02")
    assert api.call("post", f"/api/admin/treks/{t['id']}/status", admin, status="Completed")[0] == 400
