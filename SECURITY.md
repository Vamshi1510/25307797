# PantryShare Security Notes: Version 5 (Request Protection)

This milestone secures browser-initiated POST requests and prevents stored XSS.

## Security Controls in This Milestone

| ID | Requirement | Status in v5 |
|---|---|---|
| SR-4 | Validate a session-bound `csrf_token` on every POST request using `hmac.compare_digest` | Implemented |
| SR-3c | Reject invalid quantities, dates, and oversized fields on the server | Implemented |
| SR-4b | Rely on Jinja autoescaping so HTML/script tags in listing fields render as plain text | Implemented |

## Demonstration Idea

1. Submit any POST form without `csrf_token` and observe HTTP `400`.
2. Save a listing note containing `<script>alert(1)</script>` and verify it displays literally as text rather than executing.
