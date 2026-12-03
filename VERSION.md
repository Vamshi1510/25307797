# Version 6 — Monitoring

**Goal:** make suspicious or important activity easier to detect.

Repeated failed logins are throttled by normalized username and a hash of the client address. Successful inventory changes create small audit events containing the actor, action, record ID, and time—but not passwords or submitted form contents.

**Demonstrate:** generate repeated failed logins and inspect the database’s `login_attempts` table; make a listing change and inspect the coordinator audit page.

**Next:** complete browser-facing response hardening and deployment guidance.
