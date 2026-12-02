# PantryShare Security Notes: Version 3 (Authentication)

This milestone adds identity verification and protects session cookies.

## Security Controls in This Milestone

| ID | Requirement | Status in v3 |
|---|---|---|
| SR-1 | Hash passwords with Werkzeug adaptive hashing (`generate_password_hash` / `check_password_hash`) | Designed |
| SR-1b | Use a dummy hash check when a username is missing to reduce timing differences | Designed |
| SR-6a | Set `HttpOnly` and `SameSite=Lax` on session cookies | Designed |

## Demonstration Idea

Try signing in with an invalid username or a quote-based string like `' OR '1'='1`. The login fails with a generic error, and the `users` table only holds password hashes.
