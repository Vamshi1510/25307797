# PantryShare Security Notes: Version 6 (Monitoring)

This milestone adds abuse detection and accountability without logging sensitive data.

## Security Controls in This Milestone

| ID | Requirement | Status in v6 |
|---|---|---|
| SR-5 | Throttle repeated failed logins (5 attempts per 15-minute window, 15-minute lockout) | Implemented |
| SR-5b | Hash client IP addresses before storing them in `login_attempts` | Implemented |
| SR-5c | Record coordinator create, update, and delete actions in `audit_log` without passwords or form contents | Implemented |

## Demonstration Idea

1. Enter wrong passwords five times in a row to trigger the temporary lockout.
2. Sign in as `demo-coordinator`, create or edit a listing, and open the **Audit events** page to view the recorded event.
