# PantryShare Security Notes: Version 1 (Foundation)

This milestone sets the initial security goals before any feature code is written.

## Planned Security Requirements

| ID | Requirement | Status in v1 |
|---|---|---|
| SR-1 | Store passwords as adaptive hashes and avoid account enumeration on login | Planned |
| SR-2 | Enforce coordinator and volunteer permissions on the server | Planned |
| SR-3 | Use parameterized SQL and server-side input validation | Planned |
| SR-4 | Require a session-bound CSRF token on state-changing POST requests | Planned |
| SR-5 | Throttle repeated failed logins and record minimal inventory audit events | Planned |
| SR-6 | Set restrictive browser security headers and secure cookie flags | Planned |

## Architecture Direction

The application uses a server-rendered Flask architecture backed by SQLite. All untrusted user input crosses a server boundary where validation, authentication, and authorization checks will live.
