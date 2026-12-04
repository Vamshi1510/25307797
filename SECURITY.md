# PantryShare Security Notes: Version 7 (Web Hardening)

This milestone hardens HTTP responses and separates local demo settings from production requirements.

## Security Controls in This Milestone

| ID | Requirement | Status in v7 |
|---|---|---|
| SR-6 | Set `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`, and `Cache-Control: no-store` | Implemented |
| SR-6b | Support `COOKIE_SECURE=1` for HTTPS deployments and enforce `MAX_CONTENT_LENGTH` (16 KB) | Implemented |

## Demonstration Idea

Open browser developer tools on any page and inspect the response headers to confirm CSP, `X-Frame-Options`, `X-Content-Type-Options`, and `Cache-Control` are present.
