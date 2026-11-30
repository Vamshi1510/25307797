# PantryShare: Version 1 (Foundation)

PantryShare is a community food-rescue inventory web application. Coordinators record surplus food items, and volunteers view what is available for pickup.

## Version 1 Scope

This folder represents the starting milestone. It defines the problem domain, the two user roles (`coordinator` and `volunteer`), the core listing fields, and the initial project layout. Application code is only stored in `v8-final`.

## Included Files

- `VERSION.md`: Milestone goals and next steps.
- `SECURITY.md`: Initial security baseline and planned controls.
- `requirements.txt`: Runtime Python dependency (`Flask`).
- `requirements-dev.txt`: Development and SAST dependencies (`bandit`).
- `instance/pantryshare.sqlite`: Initialized SQLite database file.

## Planned Roles and Fields

- **Coordinator:** Full create, read, update, and delete access to food listings, plus audit log review.
- **Volunteer:** Read-only access to food listings.
- **Listing fields:** Name, quantity, unit, pickup location, best-before date, and notes.

## Running the Application

To run the working application, use `v8-final` and follow the instructions in `v8-final/README.md`.
