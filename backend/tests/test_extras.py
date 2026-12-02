def test_profile_update(api):
    u = api.register_user(1)
    assert api.call("put", "/api/user/profile", u, name="New", phone="9000000000")[0] == 200
    assert api.call("get", "/api/user/profile", u)[1]["name"] == "New"
    assert api.call("put", "/api/user/profile", u, name="", phone="12")[0] == 400


def test_admin_reports(api, admin, open_trek):
    tid, _ = open_trek
    api.call("post", f"/api/user/treks/{tid}/book", api.register_user(1))
    code, r = api.call("get", "/api/admin/reports", admin)
    assert code == 200 and r["popular_treks"][0]["bookings"] == 1
    assert len(api.call("get", "/api/admin/bookings", admin)[1]) == 1


def test_reports_admin_only(api):
    assert api.call("get", "/api/admin/reports", api.register_user(1))[0] == 403
