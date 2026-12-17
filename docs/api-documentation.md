# HireSense AI — API Documentation

## Base URL

```
http://localhost:8000
```

## Authentication

Most endpoints require a JWT access token obtained from `/api/v1/auth/login`. Include it in the request header:

```
Authorization: Bearer <access_token>
```

## Endpoints

### Authentication

#### POST /api/v1/auth/register
Register a new user.

**Body:**
```json
{
  "full_name": "string",
  "email": "string",
  "password": "string",
  "role": "RECRUITER" | "ADMIN"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "email": "string",
  "role": "string",
  "message": "User registered successfully"
}
```

#### POST /api/v1/auth/login
Authenticate and receive JWT access token.

**Body:**
```json
{
  "email": "string",
  "password": "string"
}
```

**Response (200):**
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

#### GET /api/v1/auth/me
Get current authenticated user.

**Response (200):**
```json
{
  "id": "uuid",
  "full_name": "string",
  "email": "string",
  "role": "string",
  "is_active": true
}
```

### Users

#### GET /api/v1/users/me
Get current user profile.

**Response (200):** UserResponse

#### PATCH /api/v1/users/me
Update current user profile.

**Body:** UserUpdate (partial)

**Response (200):** UserResponse

### Companies

#### POST /api/v1/companies/
Create a company. Requires recruiter role.

**Body:** CompanyCreate

**Response (201):** CompanyResponse

#### GET /api/v1/companies/
List companies for the current recruiter.

**Query:** `skip` (int), `limit` (int)

**Response (200):** List[CompanyResponse]

#### GET /api/v1/companies/{company_id}
Get a company by ID. Requires ownership.

**Response (200):** CompanyResponse

#### PATCH /api/v1/companies/{company_id}
Update a company. Requires recruiter role and ownership.

**Body:** CompanyUpdate (partial)

**Response (200):** CompanyResponse

#### DELETE /api/v1/companies/{company_id}
Delete a company. Requires recruiter role and ownership.

**Response (204):** No content

### Jobs

#### POST /api/v1/jobs/
Create a job. Requires recruiter role.

**Body:** JobCreate

**Response (201):** JobResponse

#### GET /api/v1/jobs/
List jobs for the current recruiter.

**Query:** `skip` (int), `limit` (int), `status` (DRAFT|ACTIVE|CLOSED)

**Response (200):** List[JobResponse]

#### GET /api/v1/jobs/{job_id}
Get a job by ID. Requires ownership.

**Response (200):** JobResponse

#### PATCH /api/v1/jobs/{job_id}
Update a job. Requires recruiter role and ownership.

**Body:** JobUpdate (partial)

**Response (200):** JobResponse

#### DELETE /api/v1/jobs/{job_id}
Delete a job. Requires recruiter role and ownership.

**Response (204):** No content

### Candidates

#### POST /api/v1/candidates/
Create a candidate.

**Body:** CandidateCreate

**Response (201):** CandidateResponse

#### GET /api/v1/candidates/
List candidates.

**Query:** `skip` (int), `limit` (int)

**Response (200):** List[CandidateResponse]

#### GET /api/v1/candidates/{candidate_id}
Get a candidate by ID.

**Response (200):** CandidateResponse

#### PATCH /api/v1/candidates/{candidate_id}
Update a candidate.

**Body:** CandidateUpdate (partial)

**Response (200):** CandidateResponse

#### DELETE /api/v1/candidates/{candidate_id}
Delete a candidate.

**Response (204):** No content

### Applications

#### POST /api/v1/applications/
Create a job application. Requires recruiter role and job ownership.

**Body:** ApplicationCreate

**Response (201):** ApplicationResponse

#### GET /api/v1/applications/
List applications.

**Query:** `skip` (int), `limit` (int), `job_id` (uuid)

**Response (200):** List[ApplicationResponse]

#### GET /api/v1/applications/{application_id}
Get an application by ID. Requires job ownership.

**Response (200):** ApplicationResponse

#### PATCH /api/v1/applications/{application_id}
Update an application. Requires recruiter role and job ownership.

**Body:** ApplicationUpdate (partial)

**Response (200):** ApplicationResponse

#### DELETE /api/v1/applications/{application_id}
Delete an application. Requires recruiter role and job ownership.

**Response (204):** No content

## Health Endpoints

#### GET /health
Basic health check.

**Response (200):**
```json
{
  "status": "healthy",
  "project": "HireSense AI"
}
```

#### GET /health/ready
Readiness check (database + Redis).

**Response (200):**
```json
{
  "status": "healthy",
  "database": "healthy",
  "redis": "healthy"
}
```

## Error Responses

| Status | Description |
|--------|-------------|
| 400 | Bad request |
| 401 | Unauthorized (missing or invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Resource not found |
| 409 | Conflict (duplicate email, duplicate application) |
| 422 | Validation error |

## Swagger UI

Interactive API documentation available at `http://localhost:8000/docs`.
