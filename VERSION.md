# Version 5 — Request Protection

**Goal:** defend state-changing browser requests and validate data consistently.

All POST requests require a session-bound CSRF token. Listing fields have explicit type, date, and length validation; user-provided text is rendered through Jinja autoescaping.

**Demonstrate:** remove a form token and submit again; the server rejects the request. Enter markup in a listing note and verify it is displayed as text.

**Next:** add login throttling and a useful, privacy-conscious audit trail.
