def test_anonymous_blocked(api):
    assert api.call("get", "/api/admin/dashboard")[0] == 401


def test_staff_cannot_use_admin_api(api, open_trek):
    _, staff = open_trek
    assert api.call("get", "/api/admin/dashboard", staff)[0] == 403


def test_trekker_cannot_use_staff_api(api, open_trek):
    tid, _ = open_trek
    assert api.call("get", f"/api/staff/treks/{tid}", api.register_user(1))[0] == 403


def test_staff_only_manages_own_trek(api, admin, open_trek):
    tid, _ = open_trek
    api.call("post", "/api/admin/staff", admin, name="Other", email="o@x.com", phone="9999999990", password="secret1")
    other = api.login("o@x.com", "secret1")
    assert api.call("get", f"/api/staff/treks/{tid}", other)[0] == 403
    assert api.call("post", f"/api/staff/treks/{tid}/status", other, status="Closed")[0] == 403


def test_blacklisted_user_blocked(api, admin):
    token = api.register_user(1)
    uid = api.call("get", "/api/admin/users", admin)[1][0]["id"]
    api.call("post", f"/api/admin/users/{uid}/status", admin, status="Blacklisted")
    assert api.call("get", "/api/user/bookings", token)[0] == 403           # old token stops working
    assert api.call("post", "/api/auth/login", email="u1@x.com", password="secret1")[0] == 403


def test_trekker_cannot_self_register_as_admin(api):
    api.call("post", "/api/auth/register", name="Evil", email="e@x.com", phone="9876543210", password="secret1", role="admin")
    token = api.login("e@x.com", "secret1")
    assert api.call("get", "/api/admin/dashboard", token)[0] == 403


def test_staff_registration_needs_admin_activation(api, admin):
    api.call("post", "/api/auth/register", name="St", email="st@x.com", phone="9876543210", password="secret1", role="staff")
    assert api.call("post", "/api/auth/login", email="st@x.com", password="secret1")[0] == 403   # Inactive
    sid = [s for s in api.call("get", "/api/admin/staff", admin)[1] if s["email"] == "st@x.com"][0]["id"]
    api.call("post", f"/api/admin/staff/{sid}/status", admin, status="Active")
    assert api.call("post", "/api/auth/login", email="st@x.com", password="secret1")[0] == 200
