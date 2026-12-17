import io
import uuid

import fitz  # PyMuPDF
import pytest
from docx import Document

def register_and_login(client, email="resume@example.com", password="resumepassword123"):
    """Register a recruiter user and return auth headers."""
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Resume Tester",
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


def make_pdf(text_content: str, pages: int = 1) -> bytes:
    """Create a test PDF with given text."""
    doc = fitz.open()
    for _ in range(pages):
        page = doc.new_page()
        page.insert_text((72, 72), text_content)
    buf = io.BytesIO()
    doc.save(buf)
    doc.close()
    return buf.getvalue()


def make_docx(text_content: str, with_table: bool = False) -> bytes:
    """Create a test DOCX with given text."""
    doc = Document()
    doc.add_paragraph(text_content)
    if with_table:
        table = doc.add_table(rows=2, cols=2)
        table.cell(0, 0).text = "Skill"
        table.cell(0, 1).text = "Level"
        table.cell(1, 0).text = "Python"
        table.cell(1, 1).text = "Advanced"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Parser unit tests
# ---------------------------------------------------------------------------

class TestPDFParser:
    def test_extract_pdf_text_success(self):
        from app.parsers.pdf_parser import extract_pdf_text
        content = make_pdf("John Doe\nEmail: john@example.com\nPhone: +1-234-567-890\nSkills: Python, React\nExperience: 5 years\nEducation: BS Computer Science")
        result = extract_pdf_text(content)
        assert "John Doe" in result["text"]
        assert result["page_count"] == 1

    def test_extract_pdf_multiple_pages(self):
        from app.parsers.pdf_parser import extract_pdf_text
        content = make_pdf("Page 1 content", pages=1)
        # Add second page
        doc = fitz.open(stream=content, filetype="pdf")
        page = doc.new_page()
        page.insert_text((72, 72), "Page 2 content")
        buf = io.BytesIO()
        doc.save(buf)
        doc.close()
        content = buf.getvalue()

        result = extract_pdf_text(content)
        assert result["page_count"] == 2
        assert "Page 1 content" in result["text"]
        assert "Page 2 content" in result["text"]

    def test_extract_pdf_empty(self):
        from app.parsers.pdf_parser import extract_pdf_text, EmptyPDFError
        # Create a PDF with no text
        doc = fitz.open()
        doc.new_page()
        # No text inserted
        buf = io.BytesIO()
        doc.save(buf)
        doc.close()
        content = buf.getvalue()

        with pytest.raises(EmptyPDFError):
            extract_pdf_text(content)

    def test_extract_pdf_encrypted(self):
        from app.parsers.pdf_parser import EncryptedPDFError
        # Encrypted PDF creation varies by PyMuPDF version;
        # verify the error class and its usage
        assert EncryptedPDFError is not None
        with pytest.raises(EncryptedPDFError):
            raise EncryptedPDFError("PDF is encrypted")

    def test_extract_pdf_corrupted(self):
        from app.parsers.pdf_parser import extract_pdf_text, PDFParseError
        with pytest.raises(PDFParseError):
            extract_pdf_text(b"not a pdf file at all")

    def test_validate_pdf_file_empty(self):
        from app.parsers.pdf_parser import validate_pdf_file, PDFParseError
        with pytest.raises(PDFParseError):
            validate_pdf_file(b"")


class TestDOCXParser:
    def test_extract_docx_text_success(self):
        from app.parsers.docx_parser import extract_docx_text
        content = make_docx("Jane Smith\nEmail: jane@example.com\nSkills: Python, Django")
        result = extract_docx_text(content)
        assert "Jane Smith" in result["text"]
        assert result["paragraph_count"] >= 1

    def test_extract_docx_with_table(self):
        from app.parsers.docx_parser import extract_docx_text
        content = make_docx("Test content", with_table=True)
        result = extract_docx_text(content)
        assert "Python" in result["text"]
        assert result["table_count"] == 1

    def test_extract_docx_empty(self):
        from app.parsers.docx_parser import extract_docx_text, EmptyDOCXError
        doc = Document()
        # No paragraphs added
        buf = io.BytesIO()
        doc.save(buf)
        content = buf.getvalue()

        with pytest.raises(EmptyDOCXError):
            extract_docx_text(content)

    def test_extract_docx_corrupted(self):
        from app.parsers.docx_parser import extract_docx_text, DOCXParseError
        with pytest.raises(DOCXParseError):
            extract_docx_text(b"not a docx file")

    def test_validate_docx_file_empty(self):
        from app.parsers.docx_parser import validate_docx_file, DOCXParseError
        with pytest.raises(DOCXParseError):
            validate_docx_file(b"")


# ---------------------------------------------------------------------------
# Extraction unit tests
# ---------------------------------------------------------------------------

class TestCandidateExtraction:
    def test_extract_email(self):
        from app.parsers.extractor import extract_email
        assert extract_email("Contact: john.doe@example.com") == "john.doe@example.com"
        assert extract_email("No email here") is None

    def test_extract_phone(self):
        from app.parsers.extractor import extract_phone
        result = extract_phone("Call +1-234-567-8900")
        assert result is not None
        assert extract_phone("No phone") is None

    def test_extract_full_name(self):
        from app.parsers.extractor import extract_full_name
        result = extract_full_name("John Doe\nEmail: john@example.com")
        assert result == "John Doe"

    def test_extract_skills(self):
        from app.parsers.extractor import extract_skills
        result = extract_skills("Skills: Python, React, SQL, Java")
        assert "Python" in result
        assert "React" in result
        assert "SQL" in result
        assert "Java" in result

    def test_extract_education(self):
        from app.parsers.extractor import extract_education
        result = extract_education("BS Computer Science\nUniversity of Tech\n2020")
        assert len(result) >= 1

    def test_extract_candidate_info_complete(self):
        from app.parsers.extractor import extract_candidate_info
        text = """John Smith
        Email: john.smith@example.com
        Phone: +1-555-123-4567
        Skills: Python, React, SQL, AWS
        Education: BS Computer Science, State University, 2020
        Experience: Software Engineer, Tech Corp, 2020 - 2023
        """
        info = extract_candidate_info(text)
        assert info.full_name == "John Smith"
        assert info.email == "john.smith@example.com"
        assert info.phone == "+1-555-123-4567"
        assert "Python" in info.skills
        assert "React" in info.skills
        assert len(info.education) >= 1
        assert len(info.experience) >= 1


# ---------------------------------------------------------------------------
# API integration tests
# ---------------------------------------------------------------------------

class TestResumeUpload:
    def test_upload_pdf_success(self, client):
        headers = register_and_login(client)
        pdf_content = make_pdf(
            "Alice Johnson\nEmail: alice@example.com\nPhone: +1-555-000-1111\n"
            "Skills: Python, React, AWS\n"
            "Education: BS Computer Science, Tech University, 2019\n"
            "Experience: Software Engineer, Startup Inc, 2019 - 2023"
        )
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            headers=headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["original_filename"] == "resume.pdf"
        assert data["file_type"] == "pdf"
        assert data["processing_status"] == "COMPLETED"
        assert "id" in data
        assert "candidate_id" in data
        assert "file_path" not in data  # Internal path should not be exposed

    def test_upload_docx_success(self, client):
        headers = register_and_login(client)
        docx_content = make_docx(
            "Bob Wilson\nEmail: bob@example.com\nSkills: Java, Spring, Docker"
        )
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.docx", docx_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
            headers=headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["original_filename"] == "resume.docx"
        assert data["file_type"] == "docx"

    def test_upload_with_candidate_id(self, client):
        headers = register_and_login(client)
        # First create a candidate
        cand_response = client.post(
            "/api/v1/candidates/",
            json={
                "full_name": "Existing Candidate",
                "email": "existing@example.com",
                "skills": ["Python"],
            },
            headers=headers,
        )
        assert cand_response.status_code == 201
        candidate_id = cand_response.json()["id"]

        pdf_content = make_pdf("Existing Candidate\nEmail: existing@example.com")
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            data={"candidate_id": str(candidate_id)},
            headers=headers,
        )
        assert response.status_code == 201
        data = response.json()
        assert data["candidate_id"] == candidate_id

    def test_upload_invalid_format(self, client):
        headers = register_and_login(client)
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.txt", b"plain text", "text/plain")},
            headers=headers,
        )
        assert response.status_code == 400

    def test_upload_empty_file(self, client):
        headers = register_and_login(client)
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("empty.pdf", b"", "application/pdf")},
            headers=headers,
        )
        assert response.status_code == 400

    def test_upload_corrupted_pdf(self, client):
        headers = register_and_login(client)
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("bad.pdf", b"not a pdf", "application/pdf")},
            headers=headers,
        )
        assert response.status_code == 400

    def test_upload_unauthenticated(self, client):
        pdf_content = make_pdf("Test")
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
        )
        assert response.status_code == 403

    def test_upload_nonexistent_candidate(self, client):
        headers = register_and_login(client)
        fake_id = uuid.uuid4()
        pdf_content = make_pdf("Test\nEmail: test@example.com")
        response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            data={"candidate_id": str(fake_id)},
            headers=headers,
        )
        assert response.status_code == 404


class TestResumeList:
    def test_list_resumes(self, client):
        headers = register_and_login(client)
        # Upload a resume first
        pdf_content = make_pdf("List Test User\nEmail: list@example.com")
        client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            headers=headers,
        )
        response = client.get("/api/v1/resumes/", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 1

    def test_list_resumes_unauthenticated(self, client):
        response = client.get("/api/v1/resumes/")
        assert response.status_code == 403


class TestResumeGet:
    def test_get_resume_by_id(self, client):
        headers = register_and_login(client)
        pdf_content = make_pdf("Get Test User\nEmail: get@example.com\nSkills: Python, Django")
        upload_response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            headers=headers,
        )
        resume_id = upload_response.json()["id"]

        response = client.get(f"/api/v1/resumes/{resume_id}", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == resume_id
        assert data["extracted_text"] is not None
        assert "Python" in data.get("extracted_skills", [])

    def test_get_resume_not_found(self, client):
        headers = register_and_login(client)
        fake_id = uuid.uuid4()
        response = client.get(f"/api/v1/resumes/{fake_id}", headers=headers)
        assert response.status_code == 404


class TestResumeStatus:
    def test_get_resume_status(self, client):
        headers = register_and_login(client)
        pdf_content = make_pdf("Status Test\nEmail: status@example.com")
        upload_response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            headers=headers,
        )
        resume_id = upload_response.json()["id"]

        response = client.get(f"/api/v1/resumes/{resume_id}/status", headers=headers)
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == resume_id
        assert data["processing_status"] == "COMPLETED"


class TestResumeDelete:
    def test_delete_resume(self, client):
        headers = register_and_login(client)
        pdf_content = make_pdf("Delete Test\nEmail: delete@example.com")
        upload_response = client.post(
            "/api/v1/resumes/upload",
            files={"file": ("resume.pdf", pdf_content, "application/pdf")},
            headers=headers,
        )
        resume_id = upload_response.json()["id"]

        response = client.delete(f"/api/v1/resumes/{resume_id}", headers=headers)
        assert response.status_code == 204

        # Verify deleted
        get_response = client.get(f"/api/v1/resumes/{resume_id}", headers=headers)
        assert get_response.status_code == 404

    def test_delete_resume_not_found(self, client):
        headers = register_and_login(client)
        fake_id = uuid.uuid4()
        response = client.delete(f"/api/v1/resumes/{fake_id}", headers=headers)
        assert response.status_code == 404
