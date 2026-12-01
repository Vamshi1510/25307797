# Version 2 — Storage and CRUD

**Goal:** replace transient demo data with a SQLite-backed inventory.

The final implementation uses a relational schema and parameterized statements for create, read, update, and delete operations. Input validation, limits, and database constraints are added so malformed listings are rejected at the server boundary.

**Demonstrate:** create, edit, search, and delete a listing, then restart the app and confirm that the stored data remains.

**Next:** introduce distinct accounts and safely stored passwords.
