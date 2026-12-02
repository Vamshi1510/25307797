# Version 4 — Role-Based Access

**Goal:** make the two user types meaningfully different.

Coordinators can manage food listings. Volunteers can view them but cannot create, edit, or delete them. Permissions are checked in server-side route handlers, so hiding a button is not treated as an access control.

**Demonstrate:** submit a write request while signed in as a volunteer and confirm that the server denies it.

**Next:** add CSRF defenses and tighten validation.
