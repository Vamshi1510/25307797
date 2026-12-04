# Version 8: Final Build

**Goal:** deliver the complete PantryShare demonstration application.

This version combines persistent inventory CRUD, coordinator/volunteer roles, password hashing, CSRF validation, input validation, login throttling, audit events, hardened response headers, setup instructions, and automated tests. It is the only version in this project intended to be run as the final build.

**Acceptance checks:** run the setup instructions in the root README; test both roles; try a failed CSRF submission and quote-based login input; run the test suite; inspect the response security headers.

See [SECURITY.md](SECURITY.md) for security requirements, architecture, test cases, and limitations.
