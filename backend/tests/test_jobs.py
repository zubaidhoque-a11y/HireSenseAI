from app.core.security import create_access_token


def get_auth_headers(client, email="recruiter@test.com", password="testpassword123"):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Recruiter",
            "email": email,
            "password": password,
            "role": "RECRUITER",
        },
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_job(client):
    headers = get_auth_headers(client)
    # First create a company
    company_response = client.post(
        "/api/v1/companies/",
        json={
            "name": "Test Company",
            "description": "A test company",
            "industry": "Technology",
        },
        headers=headers,
    )
    assert company_response.status_code == 201
    company_id = company_response.json()["id"]

    response = client.post(
        "/api/v1/jobs/",
        json={
            "company_id": company_id,
            "title": "Software Engineer",
            "description": "We are hiring a software engineer",
            "location": "San Francisco",
            "employment_type": "Full-time",
            "experience_level": "Mid-level",
            "required_skills": ["Python", "FastAPI"],
            "preferred_skills": ["React", "AWS"],
            "minimum_experience": 3,
            "maximum_experience": 7,
            "status": "DRAFT",
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Software Engineer"
    assert data["status"] == "DRAFT"
    assert data["company_id"] == company_id
    assert "id" in data


def test_get_jobs(client):
    headers = get_auth_headers(client)
    response = client.get("/api/v1/jobs/", headers=headers)
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_get_job_by_id(client):
    headers = get_auth_headers(client)
    company_response = client.post(
        "/api/v1/companies/",
        json={"name": "Test Company", "industry": "Tech"},
        headers=headers,
    )
    company_id = company_response.json()["id"]

    job_response = client.post(
        "/api/v1/jobs/",
        json={
            "company_id": company_id,
            "title": "Test Job",
            "description": "A test job",
            "status": "ACTIVE",
        },
        headers=headers,
    )
    job_id = job_response.json()["id"]

    response = client.get(f"/api/v1/jobs/{job_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == job_id
    assert data["title"] == "Test Job"


def test_get_job_not_found(client):
    headers = get_auth_headers(client)
    import uuid
    response = client.get(f"/api/v1/jobs/{uuid.uuid4()}", headers=headers)
    assert response.status_code == 404


def test_update_job(client):
    headers = get_auth_headers(client)
    company_response = client.post(
        "/api/v1/companies/",
        json={"name": "Test Company"},
        headers=headers,
    )
    company_id = company_response.json()["id"]

    job_response = client.post(
        "/api/v1/jobs/",
        json={
            "company_id": company_id,
            "title": "Original Title",
            "description": "Original description",
            "status": "DRAFT",
        },
        headers=headers,
    )
    job_id = job_response.json()["id"]

    response = client.patch(
        f"/api/v1/jobs/{job_id}",
        json={"title": "Updated Title", "status": "ACTIVE"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"
    assert data["status"] == "ACTIVE"


def test_delete_job(client):
    headers = get_auth_headers(client)
    company_response = client.post(
        "/api/v1/companies/",
        json={"name": "Test Company"},
        headers=headers,
    )
    company_id = company_response.json()["id"]

    job_response = client.post(
        "/api/v1/jobs/",
        json={
            "company_id": company_id,
            "title": "To Delete",
            "description": "Will be deleted",
            "status": "DRAFT",
        },
        headers=headers,
    )
    job_id = job_response.json()["id"]

    response = client.delete(f"/api/v1/jobs/{job_id}", headers=headers)
    assert response.status_code == 204

    get_response = client.get(f"/api/v1/jobs/{job_id}", headers=headers)
    assert get_response.status_code == 404


def test_job_filter_by_status(client):
    headers = get_auth_headers(client)
    company_response = client.post(
        "/api/v1/companies/",
        json={"name": "Test Company"},
        headers=headers,
    )
    company_id = company_response.json()["id"]

    client.post(
        "/api/v1/jobs/",
        json={"company_id": company_id, "title": "Job 1", "description": "Desc", "status": "ACTIVE"},
        headers=headers,
    )
    client.post(
        "/api/v1/jobs/",
        json={"company_id": company_id, "title": "Job 2", "description": "Desc", "status": "DRAFT"},
        headers=headers,
    )

    response = client.get("/api/v1/jobs/?status=ACTIVE", headers=headers)
    assert response.status_code == 200
    jobs = response.json()
    assert all(j["status"] == "ACTIVE" for j in jobs)
