# Version 3 — Authentication

**Goal:** identify users before granting access to the application.

Accounts are created through Flask CLI commands, not open public registration. Passwords are stored as adaptive hashes; login failures use a generic response, and session cookies are configured with HTTP-only and SameSite protections.

**Demonstrate:** sign in as the seeded coordinator and volunteer, and verify that the stored database contains password hashes rather than passwords.

**Next:** enforce role-based permissions on every write route.
