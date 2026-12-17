import uuid

from fastapi.testclient import TestClient


def register_and_login(
    client: TestClient, email="candidate@example.com", password="candidatepassword123"
):
    """Register a recruiter user and return auth headers."""
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Candidate Tester",
            "email": email,
            "password": password,
            "role": "RECRUITER",
        },
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_candidate(client):
    headers = register_and_login(client)
    response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "John Candidate",
            "email": "john@example.com",
            "phone": "+1234567890",
            "location": "New York",
            "total_experience": 5,
            "education": [{"degree": "BS", "field": "Computer Science"}],
            "skills": ["Python", "React", "SQL"],
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["full_name"] == "John Candidate"
    assert data["email"] == "john@example.com"
    assert data["skills"] == ["Python", "React", "SQL"]
    assert "id" in data
    assert "recruiter_id" in data


def test_get_candidates(client):
    headers = register_and_login(client)
    client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Candidate 1",
            "email": "candidate1@example.com",
            "skills": ["Python"],
        },
        headers=headers,
    )
    client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Candidate 2",
            "email": "candidate2@example.com",
            "skills": ["Java"],
        },
        headers=headers,
    )
    response = client.get("/api/v1/candidates/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_candidate_by_id(client):
    headers = register_and_login(client)
    create_response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Single Candidate",
            "email": "single@example.com",
            "skills": ["Go"],
        },
        headers=headers,
    )
    candidate_id = create_response.json()["id"]

    response = client.get(f"/api/v1/candidates/{candidate_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == candidate_id
    assert data["full_name"] == "Single Candidate"


def test_get_candidate_not_found(client):
    headers = register_and_login(client)
    import uuid

    response = client.get(f"/api/v1/candidates/{uuid.uuid4()}", headers=headers)
    assert response.status_code == 404


def test_update_candidate(client):
    headers = register_and_login(client)
    create_response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Original Name",
            "email": "update@example.com",
            "skills": ["Python"],
        },
        headers=headers,
    )
    candidate_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/candidates/{candidate_id}",
        json={"full_name": "Updated Name", "total_experience": 7},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Updated Name"
    assert data["total_experience"] == 7


def test_delete_candidate(client):
    headers = register_and_login(client)
    create_response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "To Delete",
            "email": "delete@example.com",
            "skills": ["Python"],
        },
        headers=headers,
    )
    candidate_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/candidates/{candidate_id}", headers=headers)
    assert response.status_code == 204

    get_response = client.get(f"/api/v1/candidates/{candidate_id}", headers=headers)
    assert get_response.status_code == 404


def test_duplicate_candidate_email(client):
    headers = register_and_login(client)
    client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "First",
            "email": "dup@example.com",
            "skills": ["Python"],
        },
        headers=headers,
    )
    response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Second",
            "email": "dup@example.com",
            "skills": ["Java"],
        },
        headers=headers,
    )
    assert response.status_code == 409


def test_candidates_scoped_by_recruiter(client):
    """Candidates created by one recruiter are not visible to another."""
    headers_a = register_and_login(client, email="recruiter_a@example.com")
    headers_b = register_and_login(client, email="recruiter_b@example.com")

    client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Candidate A",
            "email": "cand-a@example.com",
            "skills": ["Python"],
        },
        headers=headers_a,
    )

    response = client.get("/api/v1/candidates/", headers=headers_b)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 0

    response = client.get("/api/v1/candidates/", headers=headers_a)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1


def test_get_candidate_other_recruiter_forbidden(client):
    """A recruiter cannot access another recruiter's candidate."""
    headers_a = register_and_login(client, email="recruiter_x@example.com")
    headers_b = register_and_login(client, email="recruiter_y@example.com")

    create_response = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Owner Candidate",
            "email": "owner@example.com",
            "skills": ["Python"],
        },
        headers=headers_a,
    )
    candidate_id = create_response.json()["id"]

    response = client.get(f"/api/v1/candidates/{candidate_id}", headers=headers_b)
    assert response.status_code == 404
