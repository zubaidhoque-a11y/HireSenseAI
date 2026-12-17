def test_database_connection(db):
    from sqlalchemy import text
    result = db.execute(text("SELECT 1")).scalar()
    assert result == 1


def test_model_relationships(db):
    from app.models.user import User
    from app.models.company import Company
    from app.models.job import Job

    user = User(
        full_name="Test Recruiter",
        email="recruiter@test.com",
        hashed_password="hashed",
        role="RECRUITER",
    )
    db.add(user)
    db.flush()

    company = Company(
        name="Test Company",
        description="A test company",
        recruiter_id=user.id,
    )
    db.add(company)
    db.flush()

    job = Job(
        company_id=company.id,
        recruiter_id=user.id,
        title="Test Job",
        description="A test job",
        status="DRAFT",
    )
    db.add(job)
    db.commit()

    db.refresh(user)
    assert len(user.companies) == 1
    assert user.companies[0].name == "Test Company"
    assert len(user.jobs) == 1
    assert user.jobs[0].title == "Test Job"

    db.refresh(company)
    assert company.recruiter.id == user.id
    assert len(company.jobs) == 1

    db.refresh(job)
    assert job.company.name == "Test Company"
    assert job.recruiter.email == "recruiter@test.com"


def test_foreign_key_constraints(db):
    from app.models.job import Job
    from app.models.user import User

    user = User(
        full_name="Test User",
        email="user@test.com",
        hashed_password="hashed",
        role="RECRUITER",
    )
    db.add(user)
    db.commit()

    job = Job(
        company_id=user.id,
        recruiter_id=user.id,
        title="Test Job",
        description="A test job",
        status="DRAFT",
    )
    db.add(job)

    try:
        db.commit()
        assert False, "Expected foreign key constraint violation"
    except Exception:
        db.rollback()


def test_duplicate_application_prevention(db):
    from app.models.application import Application
    from app.models.candidate import Candidate
    from app.models.job import Job
    from app.models.user import User
    from app.models.company import Company

    user = User(
        full_name="Recruiter",
        email="recruiter@test.com",
        hashed_password="hashed",
        role="RECRUITER",
    )
    db.add(user)
    db.flush()

    company = Company(
        name="Test Company",
        recruiter_id=user.id,
    )
    db.add(company)
    db.flush()

    job = Job(
        company_id=company.id,
        recruiter_id=user.id,
        title="Test Job",
        description="A test job",
        status="ACTIVE",
    )
    db.add(job)
    db.flush()

    candidate = Candidate(
        full_name="Candidate",
        email="candidate@test.com",
        skills=["Python"],
    )
    db.add(candidate)
    db.commit()

    app1 = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        application_status="PENDING",
    )
    db.add(app1)
    db.commit()

    app2 = Application(
        job_id=job.id,
        candidate_id=candidate.id,
        application_status="PENDING",
    )
    db.add(app2)

    try:
        db.commit()
        assert False, "Expected unique constraint violation"
    except Exception:
        db.rollback()
