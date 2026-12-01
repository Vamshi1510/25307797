# PantryShare Security Notes: Version 2 (Storage and CRUD)

This milestone addresses data storage integrity and SQL injection prevention.

## Security Controls in This Milestone

| ID | Requirement | Status in v2 |
|---|---|---|
| SR-3 | Use parameterized SQL for all reads, inserts, updates, and deletes | Designed |
| SR-3b | Validate field types, numeric ranges, ISO dates, and string lengths on the server | Designed |

## Threat Focus: SQL Injection

String concatenation in SQL queries allows attackers to alter query logic through login, search, or form fields. Every query in PantryShare uses `?` placeholders with bound parameters, and the database layer enforces type and range checks.
