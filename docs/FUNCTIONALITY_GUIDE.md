# What This App Actually Does (Easy Guide)

This is a **Trekking Management App**. It has 3 kinds of people (roles), and
each one sees a different dashboard.

## The 3 roles

### 1. Admin
- There is exactly **one** Admin account, created automatically when the app starts (no sign-up page for Admin).
- Can: create/approve/manage treks, create Trek Staff accounts, assign a staff member to a trek, see/search all users and staff, block (blacklist) or deactivate anyone, see reports and full booking history.
- Think of Admin as "runs the whole company."

### 2. Trek Staff
- Created by the Admin (staff cannot sign themselves up as staff and start working immediately - a new staff registration stays **Inactive** until Admin activates it).
- Can only see and manage the treks that **they personally** are assigned to - not other staff's treks.
- Can: open/close a trek for booking, change available slots, see who booked their trek, mark it started/completed.
- Think of staff as "runs one trek at a time."

### 3. Trekker (normal user)
- Signs up themselves on the Register page, active immediately.
- Can: browse/search/filter treks, book a trek, cancel a booking, see their own booking history, edit their own profile, export their history as a CSV file.
- Think of a trekker as "the customer."

## The life of a Trek (status flow)

A trek moves through these statuses, in order:

```
Pending -> Approved -> Open -> Closed -> Completed
```

- **Pending** - just created, not visible to trekkers yet.
- **Approved** - Admin has approved it, but it's not open for booking yet.
- **Open** - trekkers can book it. This is the ONLY status where booking is allowed.
- **Closed** - no more bookings, trip hasn't started/finished yet.
- **Completed** - the trip actually happened.

## The booking rules (the most important part of this app)

- A trekker can only book a trek that is **Open**.
- A trekker **cannot** book the same trek twice while they already have an active booking for it (no duplicates).
- A trek **cannot** be overbooked - if it has 2 slots, only 2 people can ever hold an active booking at once, even if many people click "Book" at the exact same second.
- Cancelling a booking gives the slot back, so someone else can take it.
- If an account is blocked (**Blacklisted**) or **Inactive**, it is refused immediately - even if that person is still holding an old login token from before they got blocked.

## What happens "behind the scenes"

- **Redis cache**: the list of open treks is read very often (every time someone opens Browse), so it's kept in Redis (fast memory) for a short time instead of asking the database every single time. BUT - and this is important - the actual booking step **never** trusts the cache. It always re-checks the real database, so the cache can never cause an overbooking.
- **Celery background jobs**: some work is too slow (or scheduled) to do while someone is waiting on a web page, so it runs separately, in the background:
  - **CSV export**: a trekker asks for their history as a CSV file; it's prepared in the background and downloaded once ready, instead of freezing the page.
  - **Daily reminder**: every day, checks who has a trek starting in 2 days and reminds them.
  - **Monthly report**: on the 1st of each month, builds a summary for the Admin (treks completed, how many users took part, most popular treks).

## In one sentence per role

- **Admin** sets up and oversees everything.
- **Staff** runs the treks they're assigned to.
- **Trekker** finds a trek, books it, and can cancel if plans change.
