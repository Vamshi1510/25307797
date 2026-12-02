# PantryShare Security Notes: Version 4 (Role-Based Access)

This milestone prevents broken access control (privilege escalation) between volunteers and coordinators.

## Security Controls in This Milestone

| ID | Requirement | Status in v4 |
|---|---|---|
| SR-2 | Enforce `@coordinator_required` on every listing write route on the server | Implemented |
| SR-2b | Hide coordinator-only buttons in templates for volunteers as a UI convenience, not as a security boundary | Implemented |

## Demonstration Idea

Sign in as `demo-volunteer` and manually navigate or send a request to `/items/new`. The server rejects the request with HTTP `403`.
