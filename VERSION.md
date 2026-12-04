# Version 7 — Web Hardening

**Goal:** apply defense-in-depth to browser responses and deployment configuration.

Responses include a Content Security Policy, frame protection, MIME-sniffing protection, and a restrictive referrer policy. Session cookies use HTTP-only and SameSite=Lax settings; HTTPS deployments can enable the Secure cookie flag. The app has an explicit local-demo versus production configuration boundary.

**Demonstrate:** inspect response headers in browser developer tools and check that `COOKIE_SECURE=1` is set when serving over HTTPS.

**Next:** verify the final behavior with automated functional and security regression tests.
