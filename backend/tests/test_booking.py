def test_book_success(api, open_trek):
    tid, _ = open_trek
    u = api.register_user(1)
    assert api.call("post", f"/api/user/treks/{tid}/book", u)[0] == 201


def test_duplicate_booking_blocked(api, open_trek):
    tid, _ = open_trek
    u = api.register_user(1)
    api.call("post", f"/api/user/treks/{tid}/book", u)
    assert api.call("post", f"/api/user/treks/{tid}/book", u)[0] == 409


def test_overbooking_blocked(api, open_trek):
    tid, _ = open_trek                      # trek has 2 slots
    users = [api.register_user(i) for i in range(3)]
    codes = [api.call("post", f"/api/user/treks/{tid}/book", u)[0] for u in users]
    assert codes == [201, 201, 409]


def test_cancel_frees_slot(api, open_trek):
    tid, _ = open_trek
    a, b, c = (api.register_user(i) for i in range(3))
    api.call("post", f"/api/user/treks/{tid}/book", a)
    api.call("post", f"/api/user/treks/{tid}/book", b)
    bid = api.call("get", "/api/user/bookings", a)[1][0]["id"]
    assert api.call("post", f"/api/user/bookings/{bid}/cancel", a)[0] == 200
    assert api.call("post", f"/api/user/treks/{tid}/book", c)[0] == 201


def test_closed_trek_not_bookable(api, open_trek, admin):
    tid, _ = open_trek
    api.call("post", f"/api/admin/treks/{tid}/status", admin, status="Closed")
    assert api.call("post", f"/api/user/treks/{tid}/book", api.register_user(1))[0] == 409
