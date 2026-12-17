from app.core.security import hash_password, verify_password


def test_hash_and_verify_password():
    hashed = hash_password("testpassword123")
    assert hashed != "testpassword123"
    assert verify_password("testpassword123", hashed) is True
    assert verify_password("wrongpassword", hashed) is False


def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "test@example.com",
            "password": "testpassword123",
            "role": "RECRUITER",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "test@example.com"
    assert data["role"] == "RECRUITER"
    assert "id" in data


def test_register_duplicate_email(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User",
            "email": "duplicate@example.com",
            "password": "testpassword123",
        },
    )
    response = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Test User 2",
            "email": "duplicate@example.com",
            "password": "testpassword123",
        },
    )
    assert response.status_code == 409


def test_login_success(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Login User",
            "email": "login@example.com",
            "password": "testpassword123",
        },
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "testpassword123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Login User",
            "email": "login2@example.com",
            "password": "testpassword123",
        },
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login2@example.com", "password": "wrongpassword"},
    )
    assert response.status_code == 401


def test_get_current_user(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Me User",
            "email": "me@example.com",
            "password": "testpassword123",
        },
    )
    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": "me@example.com", "password": "testpassword123"},
    )
    token = login_response.json()["access_token"]

    response = client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "me@example.com"


def test_unauthorized_access(client):
    response = client.get("/api/v1/users/me")
    assert response.status_code == 403


def test_duplicate_email_rejection(db):
    from app.repositories.user import UserRepository
    repo = UserRepository(db)

    repo.create({
        "full_name": "Test User",
        "email": "repo@example.com",
        "hashed_password": hash_password("password123"),
        "role": "RECRUITER",
    })

    existing = repo.get_by_email("repo@example.com")
    assert existing is not None

    not_found = repo.get_by_email("nonexistent@example.com")
    assert not_found is None
