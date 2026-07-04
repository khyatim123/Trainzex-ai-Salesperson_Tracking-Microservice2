# GPS Tracking Backend

## Overview

This project is a FastAPI-based backend for a salesperson live-tracking and shift-management system. It provides authentication, company and user administration, shift scheduling, location checkpointing, and visit-state tracking for mobile or web clients.

The current implementation is a working MVP-style backend with in-memory state for users, companies, shifts, and tracking activity, along with optional Redis-backed persistence for live tracking data.

## What the code does

The application exposes REST endpoints for:

- user registration and login
- super-admin bootstrap
- admin and salesperson management
- company management
- shift creation and updates
- tracking start/stop/checkpoint actions
- live location lookup
- basic visit-state inspection

It also includes security helpers for:

- JWT access and refresh tokens
- password hashing and MPIN hashing
- role-based access control
- token refresh and logout handling

## Main application flow

### 1. Authentication

The auth module supports:

- super-admin bootstrap
- signup for salesperson accounts
- login with email/password
- MPIN-based login for salespeople
- password reset flow
- refresh-token rotation
- logout and revoke handling

### 2. Company and user management

Admins and super-admins can:

- create companies
- create admins
- create salespeople
- activate or deactivate salespeople

### 3. Shift management

The system can assign shifts to salespeople and uses them to govern whether tracking is allowed at a given time.

### 4. Tracking lifecycle

Salespeople can:

- start tracking
- stop tracking
- submit location checkpoints
- retrieve their live location state

The backend stores the latest location state in Redis when available and keeps a lightweight in-memory representation of tracking state.

### 5. Visit state

The visits endpoint exposes the current tracking state for a salesperson and is intended to support future visit-detection logic.

## Project structure

- app/main.py: FastAPI application entry point and health endpoints
- app/api/routes/: route modules for auth, companies, admins, shifts, tracking, and visits
- app/api/deps.py: authentication and authorization dependencies
- app/core/: configuration, JWT helpers, Redis store, and shared state
- app/schemas/: request and response models
- tests/: API flow tests

## Key modules

### app/main.py

Creates the FastAPI app and registers all routers. It also exposes health-check endpoints:

- /health/live
- /health/ready

### app/api/routes/auth.py

Handles authentication, token issuance, password reset, MPIN setup, and account profile lookup.

### app/api/routes/company.py

Provides company create/list/update/delete operations.

### app/api/routes/admin.py

Provides admin and salesperson creation and activation/deactivation actions.

### app/api/routes/shift.py

Handles shift creation and updates.

### app/api/routes/tracking.py

Implements tracking start/stop/checkpoint operations and live-location retrieval.

### app/api/routes/visits.py

Provides a simple endpoint for retrieving visit-related tracking state.

### app/core/security.py

Contains password hashing, MPIN hashing, JWT creation, and token decoding.

### app/core/redis_store.py

Wraps Redis access behind a small helper so the app can store transient tracking state even when Redis is unavailable.

### app/core/state.py

Holds the in-memory application state used by the current MVP implementation.

## Runtime requirements

The backend depends on:

- Python 3.10+
- FastAPI
- Uvicorn
- Pydantic
- SQLAlchemy
- Redis
- Passlib and bcrypt
- python-jose

These dependencies are listed in requirements.txt.

## Setup

1. Create and activate a virtual environment
2. Install dependencies:

   pip install -r requirements.txt

3. Configure environment variables if needed, especially:

   - SECRET_KEY
   - ALGORITHM
   - DATABASE_URL
   - REDIS_URL

4. Start the server:

   uvicorn app.main:app --reload

5. Open the API docs at:

   http://127.0.0.1:8000/docs

## Docker setup

A Docker Compose configuration is included for running the API with PostgreSQL and Redis:

```bash
docker compose up --build
```

The API will be available on port 8000.

## Example API flow

### Bootstrap a super admin

```bash
curl -X POST http://127.0.0.1:8000/auth/super-admin/bootstrap \
  -H "Content-Type: application/json" \
  -d '{"email":"super@example.com","password":"StrongPass123!"}'
```

### Login

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"super@example.com","password":"StrongPass123!"}'
```

## Testing

The repository includes API flow tests using pytest.

Run them with:

```bash
pytest -q
```

## Notes

This repository is currently structured as an MVP backend. Some persistence and business rules are implemented through in-memory dictionaries and Redis, while database and Alembic support are also present for future expansion.
# Trainzex-ai-Salesperson_Tracking-Microservice1
