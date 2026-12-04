# PantryShare Demonstration Guide

Follow these steps to demonstrate the functional features and security controls in this repository.

## 1. Setup and Launch

```powershell
$env:SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
python -m flask --app app init-db
python -m flask --app app seed-demo
python -m flask --app app run
```

Save the generated passwords for `demo-coordinator` and `demo-volunteer` printed by `seed-demo`.

## 2. Functional CRUD (Coordinator)

1. Open `http://127.0.0.1:5000` and sign in as `demo-coordinator`.
2. Click **Add a listing** and create a food item (for example, `Apples`, `12`, `kg`, `Community Hall`, `2030-05-01`).
3. Use the search bar to filter by `Apples`.
4. Click **Edit** to update the quantity, then **Delete** to remove it.
5. Open **Audit events** in the top navigation bar to show `item_created`, `item_updated`, and `item_deleted` logged with UTC timestamps.

## 3. Role-Based Access Control (Volunteer)

1. Sign out and sign in as `demo-volunteer`.
2. Confirm that **Add a listing**, **Edit**, **Delete**, and **Audit events** are hidden.
3. Manually visit `http://127.0.0.1:5000/items/new` or `http://127.0.0.1:5000/audit` and show the server returns `403 Forbidden`.

## 4. Security Controls Demo

- **SQL Injection Resistance:** On the login page, enter `' OR '1'='1` as the username with any password. Show that authentication fails with a generic error (`401`).
- **XSS Prevention:** As coordinator, create a listing named `<script>alert(1)</script>`. Confirm the browser renders it literally as text rather than executing JavaScript.
- **CSRF Protection:** Use browser DevTools to remove or alter the hidden `csrf_token` field on a form and submit it. Show the server rejects it with `400 Bad Request`.
- **Login Throttling:** Enter 5 wrong passwords for a username and show the account is temporarily locked.
- **Security Headers:** Open browser DevTools -> Network tab and inspect `Content-Security-Policy`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, and `Cache-Control: no-store`.
