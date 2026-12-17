from app.core.security import create_access_token


def _get_auth_headers(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Company Recruiter",
            "email": "company@test.com",
            "password": "testpassword123",
            "role": "RECRUITER",
        },
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "company@test.com", "password": "testpassword123"},
    )
    token = login_response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_create_company(client):
    headers = _get_auth_headers(client)
    response = client.post(
        "/api/v1/companies/",
        json={
            "name": "Acme Corp",
            "description": "A great company",
            "website": "https://acme.com",
            "industry": "Technology",
        },
        headers=headers,
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Acme Corp"
    assert data["industry"] == "Technology"
    assert "id" in data


def test_get_companies(client):
    headers = _get_auth_headers(client)
    client.post(
        "/api/v1/companies/",
        json={"name": "Company 1"},
        headers=headers,
    )
    client.post(
        "/api/v1/companies/",
        json={"name": "Company 2"},
        headers=headers,
    )
    response = client.get("/api/v1/companies/", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2


def test_get_company_by_id(client):
    headers = _get_auth_headers(client)
    create_response = client.post(
        "/api/v1/companies/",
        json={"name": "Single Company"},
        headers=headers,
    )
    company_id = create_response.json()["id"]

    response = client.get(f"/api/v1/companies/{company_id}", headers=headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == company_id
    assert data["name"] == "Single Company"


def test_get_company_not_found(client):
    headers = _get_auth_headers(client)
    import uuid
    response = client.get(f"/api/v1/companies/{uuid.uuid4()}", headers=headers)
    assert response.status_code == 404


def test_update_company(client):
    headers = _get_auth_headers(client)
    create_response = client.post(
        "/api/v1/companies/",
        json={"name": "Original Name"},
        headers=headers,
    )
    company_id = create_response.json()["id"]

    response = client.patch(
        f"/api/v1/companies/{company_id}",
        json={"name": "Updated Name", "industry": "Finance"},
        headers=headers,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Updated Name"
    assert data["industry"] == "Finance"


def test_delete_company(client):
    headers = _get_auth_headers(client)
    create_response = client.post(
        "/api/v1/companies/",
        json={"name": "To Delete"},
        headers=headers,
    )
    company_id = create_response.json()["id"]

    response = client.delete(f"/api/v1/companies/{company_id}", headers=headers)
    assert response.status_code == 204

    get_response = client.get(f"/api/v1/companies/{company_id}", headers=headers)
    assert get_response.status_code == 404
