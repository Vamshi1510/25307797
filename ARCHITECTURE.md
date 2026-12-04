# PantryShare Architecture (Final Build)

## System Overview

PantryShare is a server-rendered Flask web application backed by SQLite. All untrusted browser input passes through server-side request hooks, authentication decorators, role checks, and input validation before reaching parameterized SQLite queries.

## Components

1. **Presentation Layer (`templates/`, `static/`):**
   - Server-rendered Jinja templates with automatic HTML escaping enabled.
   - Role-aware UI: coordinator action buttons are hidden for volunteer sessions.
   - Every HTML `<form>` with `method="post"` embeds a hidden `csrf_token`.

2. **Application & Security Boundary (`app.py`):**
   - `before_request`: Loads the authenticated user from `session["user_id"]` and validates `csrf_token` on all `POST` requests using `hmac.compare_digest`.
   - `after_request`: Sets `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy`, and `Cache-Control: no-store`.
   - Decorators: `@login_required` protects all application pages; `@coordinator_required` enforces `403 Forbidden` for non-coordinator write or audit requests.
   - `validate_item_form()`: Enforces string length bounds, positive numeric quantity limits, and ISO `YYYY-MM-DD` date parsing.
   - Throttling: Tracks failed login attempts by normalized username and SHA-256 hashed client address.

3. **Storage Layer (`instance/pantryshare.sqlite`):**
   - `users`: Stores `id`, unique `username`, `password_hash` (Werkzeug adaptive hash), and `role` (`coordinator` or `volunteer`).
   - `items`: Stores food listings with `CHECK` constraints and foreign key to `users(id)`.
   - `audit_log`: Stores `actor_id`, `action`, `item_id`, and UTC timestamp.
   - `login_attempts`: Tracks failed login counts, window start, and lockout expiration.
