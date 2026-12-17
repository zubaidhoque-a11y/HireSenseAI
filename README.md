# HireSense AI

An AI-powered recruitment platform that helps recruiters analyze resumes, extract candidate information, compare candidates against job descriptions, and generate explainable candidate matching insights.

## Main technologies

### Frontend
- React.js
- TypeScript
- Vite
- Tailwind CSS
- React Router DOM
- Zustand
- Axios
- Lucide React
- Recharts

### Backend
- Python
- FastAPI
- Pydantic / Pydantic Settings
- SQLAlchemy 2.0
- Alembic
- Uvicorn

### AI and Machine Learning
- LangGraph
- LangChain
- LangChain Groq
- Groq API
- Sentence Transformers
- Hugging Face Transformers

### Document Processing
- PyMuPDF
- python-docx
- Pandas
- python-multipart
- email-validator

### Database and Caching
- PostgreSQL
- Redis

### Authentication and Security
- JWT authentication
- OAuth2
- Argon2 password hashing
- Environment-based secret management

### Development and Infrastructure
- Docker
- Docker Compose
- Git
- Pytest
- Ruff

## Project structure

```
HireSense-AI/
├── frontend/               # Vite + React TypeScript application
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/     # common, layout, dashboard, candidates, resumes, jobs, analytics
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/       # API client layer (Axios)
│   │   ├── store/          # Zustand state management
│   │   ├── types/          # TypeScript type definitions
│   │   ├── utils/
│   │   ├── styles/
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── backend/                # FastAPI Python application
│   ├── app/
│   │   ├── api/v1/endpoints/  # API route handlers (auth, users, companies, jobs, candidates, applications)
│   │   ├── agents/         # LangGraph agents (Phase 3+)
│   │   ├── core/           # Configuration and security
│   │   ├── database/       # SQLAlchemy engine, session, base
│   │   ├── models/         # SQLAlchemy models (user, company, job, candidate, resume, application)
│   │   ├── schemas/        # Pydantic v2 schemas
│   │   ├── services/       # Business logic layer
│   │   ├── ml/             # ML models and utilities (Phase 3+)
│   │   ├── parsers/        # Resume parsers (Phase 3+)
│   │   ├── repositories/   # Data access layer
│   │   ├── utils/          # Redis connection manager
│   │   └── main.py         # FastAPI application entry point
│   ├── alembic/            # Database migrations
│   ├── tests/              # Pytest test suite
│   ├── requirements.txt
│   └── .env.example
├── docker/
│   ├── frontend/Dockerfile
│   └── backend/Dockerfile
├── docs/
│   ├── architecture.md
│   ├── api-documentation.md
│   └── development-roadmap.md
├── .gitignore
├── .dockerignore
├── docker-compose.yml
├── AGENTS.md
└── README.md
```

## Installation instructions

### Prerequisites

- Node.js (v20 or later) and npm
- Python (3.11 or later)
- Docker and Docker Compose
- PostgreSQL and Redis (or use Docker Compose)

### Clone the repository

```bash
git clone <repository-url>
cd HireSense-AI
```

## Environment setup

### Backend

Copy the example environment file and fill in the values:

```bash
cp backend/.env.example backend/.env
```

Edit `backend/.env` and set:
- `DATABASE_URL` — PostgreSQL connection string (use port 5433 for local Docker Compose if 5432 is occupied)
- `REDIS_URL` — Redis connection string
- `GROQ_API_KEY` — your Groq API key
- `SECRET_KEY` — a strong random secret for JWT signing
- `ENVIRONMENT` — deployment environment
- `ACCESS_TOKEN_EXPIRE_MINUTES` — JWT access token expiry
- `FRONTEND_URL` — Frontend URL for CORS configuration

Never commit `.env` to version control.

## Frontend startup instructions

```bash
cd frontend
npm install
npm run dev
```

The development server runs on `http://localhost:5173`.

Available scripts:
- `npm run dev` — start development server
- `npm run build` — production build
- `npm run lint` — run ESLint
- `npm run preview` — preview production build

## Backend startup instructions

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then run the server:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The API is available at `http://localhost:8000`. Swagger documentation at `http://localhost:8000/docs`.

Health check:

```bash
curl http://localhost:8000/health
```

Readiness check (database + Redis):

```bash
curl http://localhost:8000/health/ready
```

## Running tests

```bash
cd backend
pytest tests/ -v
```

## Database migrations

Generate a new migration:

```bash
cd backend
alembic revision --autogenerate -m "description"
```

Apply migrations:

```bash
alembic upgrade head
```

Rollback migrations:

```bash
alembic downgrade base
```

## Docker instructions

Start PostgreSQL and Redis:

```bash
docker compose up -d postgres redis
```

Check service health:

```bash
docker compose ps
```

Stop services:

```bash
docker compose down
```

Credential overrides can be set via environment variables:
- `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`
- `POSTGRES_PORT` — host port for PostgreSQL (default 5432, use 5433 if occupied locally)

Never commit `.env` or any secrets to version control.

## Future development roadmap

- Resume parsing (PDF/DOCX) with PyMuPDF and python-docx
- AI candidate matching agents with LangGraph and Groq
- Explainable matching insights with Sentence Transformers
- Recruiter dashboards and analytics
- Enhanced job and candidate management features

## API endpoints

### Authentication
- `POST /api/v1/auth/register` — Register a new user
- `POST /api/v1/auth/login` — Login and receive JWT access token
- `GET /api/v1/auth/me` — Get current authenticated user

### Users
- `GET /api/v1/users/me` — Get current user profile
- `PATCH /api/v1/users/me` — Update current user profile

### Companies
- `POST /api/v1/companies/` — Create a company
- `GET /api/v1/companies/` — List companies (paginated)
- `GET /api/v1/companies/{company_id}` — Get a company by ID
- `PATCH /api/v1/companies/{company_id}` — Update a company
- `DELETE /api/v1/companies/{company_id}` — Delete a company

### Jobs
- `POST /api/v1/jobs/` — Create a job
- `GET /api/v1/jobs/` — List jobs (paginated, filterable by status)
- `GET /api/v1/jobs/{job_id}` — Get a job by ID
- `PATCH /api/v1/jobs/{job_id}` — Update a job
- `DELETE /api/v1/jobs/{job_id}` — Delete a job

### Candidates
- `POST /api/v1/candidates/` — Create a candidate
- `GET /api/v1/candidates/` — List candidates (paginated)
- `GET /api/v1/candidates/{candidate_id}` — Get a candidate by ID
- `PATCH /api/v1/candidates/{candidate_id}` — Update a candidate
- `DELETE /api/v1/candidates/{candidate_id}` — Delete a candidate

### Applications
- `POST /api/v1/applications/` — Create a job application
- `GET /api/v1/applications/` — List applications (paginated, filterable by job)
- `GET /api/v1/applications/{application_id}` — Get an application by ID
- `PATCH /api/v1/applications/{application_id}` — Update an application
- `DELETE /api/v1/applications/{application_id}` — Delete an application

## Recruitment safeguards

- Matching results must be explainable.
- Do not use protected personal characteristics for candidate scoring.
- Do not automatically reject candidates.
- Keep final recruitment decisions under human control.
# HireSenseAI
