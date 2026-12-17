import uuid

from app.services.matching import MatchingService


def test_compute_skills_score_exact_match():
    score, matched, missing = MatchingService.compute_skills_score(
        ["Python", "FastAPI", "SQL"], ["Python", "FastAPI"], ["React"]
    )
    assert score == 100.0
    assert matched == ["fastapi", "python"]
    assert missing == []


def test_compute_skills_score_partial():
    score, matched, missing = MatchingService.compute_skills_score(
        ["Python"], ["Python", "FastAPI", "SQL"], ["AWS"]
    )
    assert score == 33.33
    assert matched == ["python"]
    assert missing == ["fastapi", "sql"]


def test_compute_skills_score_no_requirements():
    score, matched, missing = MatchingService.compute_skills_score(
        ["Python"], [], []
    )
    assert score == 50.0
    assert matched == []
    assert missing == []


def test_compute_skills_score_preferred_bonus():
    score_full, _, _ = MatchingService.compute_skills_score(
        ["Python", "AWS"], ["Python", "FastAPI"], ["AWS"]
    )
    score_base, _, _ = MatchingService.compute_skills_score(
        ["Python"], ["Python", "FastAPI"], ["AWS"]
    )
    assert score_full > score_base


def test_compute_experience_score_below_min():
    assert MatchingService.compute_experience_score(2, 5, 10) == 55.0


def test_compute_experience_score_above_max():
    assert MatchingService.compute_experience_score(12, 3, 7) == 75.0


def test_compute_experience_score_unknown():
    assert MatchingService.compute_experience_score(None, 3, 7) == 50.0


def test_compute_education_score_match():
    score = MatchingService.compute_education_score(
        [{"degree": "Bachelor of Science in Computer Science"}],
        ["Computer Science"],
    )
    assert score == 80.0


def test_compute_education_score_no_qualifications():
    assert MatchingService.compute_education_score([], []) == 50.0


def test_explain_score_contains_weights():
    explanation = MatchingService.explain_score(90.0, 80.0, 70.0, ["python"], ["sql"])
    assert "skills 50%" in explanation
    assert "experience 30%" in explanation
    assert "education 20%" in explanation
    assert "Matched required skills: python" in explanation
    assert "Missing required skills: sql" in explanation


def get_auth_headers(client, email="recruiter@match.com", password="testpassword123"):
    client.post(
        "/api/v1/auth/register",
        json={"full_name": "Recruiter", "email": email, "password": password, "role": "RECRUITER"},
    )
    login = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    token = login.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_match_and_list_flow(client):
    headers = get_auth_headers(client)

    company = client.post(
        "/api/v1/companies/",
        json={"name": "Match Co", "industry": "Tech"},
        headers=headers,
    )
    company_id = company.json()["id"]

    job = client.post(
        "/api/v1/jobs/",
        json={
            "company_id": company_id,
            "title": "Backend Engineer",
            "description": "Looking for a Python backend engineer with FastAPI and SQL experience.",
            "required_skills": ["Python", "FastAPI", "SQL"],
            "preferred_skills": ["AWS", "Docker"],
            "minimum_experience": 3,
            "maximum_experience": 8,
            "status": "ACTIVE",
        },
        headers=headers,
    )
    assert job.status_code == 201
    job_id = job.json()["id"]

    # Create candidates via API
    c1 = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Alice",
            "email": "alice@match.com",
            "skills": ["Python", "FastAPI", "SQL", "AWS"],
            "total_experience": 5,
            "education": [{"degree": "Bachelor of Science in Computer Science"}],
        },
        headers=headers,
    )
    assert c1.status_code == 201
    alice_id = c1.json()["id"]

    c2 = client.post(
        "/api/v1/candidates/",
        json={
            "full_name": "Bob",
            "email": "bob@match.com",
            "skills": ["Java", "Spring"],
            "total_experience": 2,
            "education": [],
        },
        headers=headers,
    )
    assert c2.status_code == 201
    bob_id = c2.json()["id"]

    # Match candidates to job (Groq key is fake → analysis degrades to empty → neutral scores)
    match_resp = client.post(
        f"/api/v1/matching/match/{job_id}",
        headers=headers,
    )
    assert match_resp.status_code == 200
    data = match_resp.json()
    assert data["job_id"] == str(job_id)
    assert len(data["matches"]) == 2
    # Alice (more skills) should rank above Bob
    assert data["matches"][0]["overall_score"] >= data["matches"][1]["overall_score"]
    assert data["total"] == 2

    # Each match should have explainable scores
    for m in data["matches"]:
        assert "overall_score" in m
        assert "skills_score" in m
        assert "experience_score" in m
        assert "education_score" in m
        assert "explanation" in m
        assert 0 <= m["overall_score"] <= 100

    # List matches
    list_resp = client.get(f"/api/v1/matching/matches/{job_id}", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()["matches"]) == 2

    # Get single match
    match_id = data["matches"][0]["id"]
    get_resp = client.get(f"/api/v1/matching/match/{match_id}", headers=headers)
    assert get_resp.status_code == 200
    assert get_resp.json()["id"] == str(match_id)


def test_match_requires_recruiter_and_job_ownership(client):
    # Register a second recruiter who does NOT own the job
    client.post(
        "/api/v1/auth/register",
        json={"full_name": "Other", "email": "other@match.com", "password": "password123", "role": "RECRUITER"},
    )
    login = client.post("/api/v1/auth/login", json={"email": "other@match.com", "password": "password123"})
    other_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    headers = get_auth_headers(client)
    company = client.post("/api/v1/companies/", json={"name": "Match Co 2"}, headers=headers)
    job = client.post(
        "/api/v1/jobs/",
        json={"company_id": company.json()["id"], "title": "Job", "description": "Desc", "status": "ACTIVE"},
        headers=headers,
    )
    job_id = job.json()["id"]

    # Other recruiter tries to match -> 404 (not found / no ownership)
    resp = client.post(f"/api/v1/matching/match/{job_id}", headers=other_headers)
    assert resp.status_code == 404

    resp = client.get(f"/api/v1/matching/matches/{job_id}", headers=other_headers)
    assert resp.status_code == 404
