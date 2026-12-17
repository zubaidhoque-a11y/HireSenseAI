def _create_authenticated_company_and_job(client):
    from tests.test_jobs import get_auth_headers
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
    return headers, job_id


def _create_candidate(client):
    response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Test Candidate",
            "email": "candidate@example.com",
            "skills": ["Python"],
        },
    )
    return response.json()["id"]


def test_create_application(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    response = client.post(
        "/api/v1/applications/",
        json={
            "job_id": job_id,
            "candidate_id": candidate_id,
            "application_status": "PENDING",
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["job_id"] == job_id
    assert data["candidate_id"] == candidate_id
    assert data["application_status"] == "PENDING"
    assert "id" in data


def test_get_applications(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )

    response = client.get("/api/v1/applications/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1


def test_get_application_by_id(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    create_response = client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )
    app_id = create_response.json()["id"]

    response = client.get(f"/api/v1/applications/{app_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == app_id


def test_get_application_not_found(client):
    headers, _ = _create_authenticated_company_and_job(client)
    import uuid
    response = client.get(f"/api/v1/applications/{uuid.uuid4()}", headers=headers)
    assert response.status_code == 404


def test_update_application(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    create_response = client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )
    app_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/applications/{app_id}",
        json={"application_status": "SHORTLISTED"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["application_status"] == "SHORTLISTED"


def test_delete_application(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    create_response = client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )
    app_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/applications/{app_id}", headers=headers)
    assert response.status_code == 204

    get_response = client.get(f"/api/v1/applications/{app_id}", headers=headers)
    assert get_response.status_code == 404


def test_duplicate_application_prevention(client):
    headers, job_id = _create_authenticated_company_and_job(client)
    candidate_id = _create_candidate(client)

    client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )
    response = client.post(
        "/api/v1/applications/",
        json={"job_id": job_id, "candidate_id": candidate_id},
        headers=headers,
    )
    assert response.status_code == 409
