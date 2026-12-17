# HireSense AI — Architecture

## Overview

HireSense AI is an AI-powered recruitment platform built with clean architecture principles. The system separates concerns into distinct layers: API endpoints, services, repositories, models, and database.

## Backend Architecture

### Layered Architecture

```
┌─────────────────┐
│   API Layer     │  FastAPI route handlers (endpoints/)
├─────────────────┤
│   Service Layer │  Business logic (services/)
├─────────────────┤
│ Repository Layer│  Data access (repositories/)
├─────────────────┤
│   Model Layer   │  SQLAlchemy ORM models (models/)
├─────────────────┤
│  Database Layer │  PostgreSQL + Alembic migrations
└─────────────────┘
```

### Directory Structure

```
backend/app/
├── api/v1/endpoints/   # API route handlers (HTTP layer)
├── core/               # Configuration, security (JWT, Argon2)
├── database/           # SQLAlchemy engine, session factory, base
├── models/             # SQLAlchemy ORM models
├── schemas/            # Pydantic v2 request/response schemas
├── services/           # Business logic (uses repositories)
├── repositories/       # Data access (CRUD operations)
├── utils/              # Redis connection manager
└── main.py             # FastAPI application entry point
```

### Design Patterns

- **Repository Pattern**: Abstracts data access behind repository classes
- **Service Layer**: Encapsulates business logic, coordinates repositories
- **Dependency Injection**: FastAPI `Depends` for database sessions and auth
- **Pydantic v2**: Request/response validation with `from_attributes` for ORM mode

## Database Schema

### Tables

| Table | Description |
|-------|-------------|
| `users` | System users (recruiters, admins) |
| `companies` | Company profiles owned by recruiters |
| `jobs` | Job postings linked to companies and recruiters |
| `candidates` | Candidate profiles |
| `resumes` | Resume files linked to candidates |
| `applications` | Job applications linking candidates to jobs |

### Relationships

- **User → Companies**: One-to-many (a recruiter can own multiple companies)
- **User → Jobs**: One-to-many (a recruiter can create multiple jobs)
- **Company → Jobs**: One-to-many (a company can have multiple jobs)
- **Candidate → Resumes**: One-to-many (a candidate can have multiple resumes)
- **Candidate → Applications**: One-to-many (a candidate can apply to multiple jobs)
- **Job → Applications**: One-to-many (a job can receive multiple applications)
- **Resume → Applications**: One-to-many (a resume can be used for multiple applications)

### Constraints

- `users.email` — unique, indexed
- `applications(job_id, candidate_id)` — unique (prevents duplicate applications)
- Foreign keys with `ON DELETE CASCADE` on user/company deletion
- `resumes.resume_id` → `applications.resume_id` with `ON DELETE SET NULL`

### Indexes

- `ix_users_email`
- `ix_companies_recruiter_id`
- `ix_jobs_company_id`, `ix_jobs_recruiter_id`
- `ix_candidates_email`
- `ix_resumes_candidate_id`
- `ix_applications_job_id`, `ix_applications_candidate_id`, `ix_applications_resume_id`

## Authentication Flow

1. User registers via `POST /api/v1/auth/register` (password hashed with Argon2)
2. User logs in via `POST /api/v1/auth/login` (receives JWT access token)
3. Client sends JWT in `Authorization: Bearer <token>` header for protected routes
4. `get_current_user` dependency validates JWT and returns the authenticated User
5. `require_recruiter` dependency additionally checks recruiter/admin role

## Security

- Passwords hashed with Argon2 (never stored in plain text)
- JWT access tokens with configurable expiration
- Secrets stored in environment variables (never hardcoded)
- CORS configured for frontend URL
- Authorization checks on all recruiter-owned resources
- SQLAlchemy parameterized queries prevent SQL injection

## Recruitment Safeguards

- Matching results must be explainable (Phase 3+)
- Protected personal characteristics not used for scoring
- No automatic candidate rejection
- Final recruitment decisions under human control
