import os
import uuid
from pathlib import Path
from typing import Optional, Tuple
from uuid import UUID

from fastapi import HTTPException, status, UploadFile
from sqlalchemy.orm import Session

from app.models.resume import ResumeProcessingStatus
from app.parsers import (
    extract_pdf_text,
    extract_docx_text,
    extract_candidate_info,
    EncryptedPDFError,
    EmptyPDFError,
    ImageOnlyPDFError,
    CorruptedPDFError,
    EmptyDOCXError,
    CorruptedDOCXError,
    DOCXParseError,
    PDFParseError,
)
from app.repositories.resume import ResumeRepository
from app.repositories.candidate import CandidateRepository
from app.schemas.resume import ExtractedCandidateInfo


# Upload directory outside public static
UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_EXTENSIONS = {".pdf", ".docx"}


def _ensure_upload_dir() -> None:
    """Ensure the upload directory exists."""
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def _generate_safe_filename(original_filename: str) -> str:
    """Generate a safe unique filename to prevent path traversal and collisions."""
    safe_name = os.path.basename(original_filename)
    # Remove any path separators
    safe_name = safe_name.replace("/", "_").replace("\\", "_")
    # Generate unique prefix
    unique_prefix = uuid.uuid4().hex
    return f"{unique_prefix}_{safe_name}"


def _validate_file(upload_file: UploadFile) -> Tuple[str, bytes]:
    """
    Validate uploaded file: extension, size, MIME type.
    Returns (file_extension, file_content).
    """
    # Check extension
    filename = upload_file.filename or ""
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file format: {ext}. Allowed: .pdf, .docx",
        )

    # Read content
    content = upload_file.file.read()
    upload_file.file.seek(0)

    # Check size
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file provided",
        )
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File exceeds maximum size of 10 MB",
        )

    # Validate MIME type / file signature
    if ext == ".pdf":
        if not content.startswith(b"%PDF"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File does not appear to be a valid PDF",
            )
    elif ext == ".docx":
        if not content.startswith(b"PK"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File does not appear to be a valid DOCX document",
            )

    return ext, content


def _resolve_candidate(
    db: Session,
    candidate_id: Optional[UUID],
    extracted_info: ExtractedCandidateInfo,
) -> UUID:
    """
    Resolve or create a candidate for the resume.
    
    If candidate_id is provided, validate it exists.
    If not provided, try to find existing candidate by email,
    or create a new one if email is available.
    """
    repo = CandidateRepository(db)

    if candidate_id:
        candidate = repo.get_by_id(candidate_id)
        if not candidate:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Candidate not found",
            )
        return candidate.id

    # No candidate_id provided - try to find by email
    if extracted_info.email:
        existing = repo.get_by_email(extracted_info.email)
        if existing:
            return existing.id

        # Create new candidate from extracted info
        candidate_data = {
            "full_name": extracted_info.full_name or "Unknown Candidate",
            "email": extracted_info.email,
            "phone": extracted_info.phone,
            "location": None,
            "total_experience": extracted_info.years_of_experience,
            "education": extracted_info.education,
            "skills": extracted_info.skills,
        }
        candidate = repo.create(candidate_data)
        return candidate.id

    # No email available - cannot create candidate without required fields
    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST,
        detail="candidate_id is required when candidate email cannot be extracted from the resume",
    )


def upload_resume(
    db: Session,
    upload_file: UploadFile,
    candidate_id: Optional[UUID] = None,
) -> dict:
    """
    Handle resume upload: validate, store file, extract text,
    extract candidate info, create/update candidate, persist resume record.
    
    Returns a dict with resume info (never exposes internal file paths).
    """
    _ensure_upload_dir()

    # Validate file
    ext, content = _validate_file(upload_file)
    file_type = ext.lstrip(".")

    # Generate safe filename and store
    safe_filename = _generate_safe_filename(upload_file.filename or "upload")
    file_path = UPLOAD_DIR / safe_filename

    try:
        with open(file_path, "wb") as f:
            f.write(content)
    except OSError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to store uploaded file",
        ) from exc

    # Create resume record with PENDING status
    # We need candidate_id first, but we may need to extract info to create one
    # Strategy: Create resume with PENDING, then extract, then update

    # For now, create a placeholder - we need candidate_id which is non-nullable
    # If candidate_id not provided, we need to extract first to create candidate
    # Let's extract first, then create candidate, then create resume

    # Extract text
    try:
        if file_type == "pdf":
            parse_result = extract_pdf_text(content)
        else:
            parse_result = extract_docx_text(content)
    except EncryptedPDFError as exc:
        # Clean up stored file
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except ImageOnlyPDFError as exc:
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except (EmptyPDFError, CorruptedPDFError, EmptyDOCXError, CorruptedDOCXError, DOCXParseError, PDFParseError) as exc:
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )
    except Exception as exc:
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to extract text from document",
        ) from exc

    extracted_text = parse_result["text"]

    # Extract candidate info
    extracted_info = extract_candidate_info(extracted_text)

    # Resolve candidate
    resolved_candidate_id = _resolve_candidate(db, candidate_id, extracted_info)

    # Create resume record
    resume_repo = ResumeRepository(db)
    resume_data = {
        "candidate_id": resolved_candidate_id,
        "original_filename": upload_file.filename or "unknown",
        "file_path": str(file_path),
        "file_type": file_type,
        "extracted_text": extracted_text,
        "processing_status": ResumeProcessingStatus.PROCESSING,
        "extracted_full_name": extracted_info.full_name,
        "extracted_email": str(extracted_info.email) if extracted_info.email else None,
        "extracted_phone": extracted_info.phone,
        "extracted_skills": extracted_info.skills,
        "extracted_education": extracted_info.education,
        "extracted_experience": extracted_info.experience,
        "extracted_years_of_experience": extracted_info.years_of_experience,
    }

    try:
        resume = resume_repo.create(resume_data)
        # Mark as COMPLETED since extraction succeeded
        resume_repo.update_status(resume, ResumeProcessingStatus.COMPLETED)
    except Exception as exc:
        # Clean up stored file on DB failure
        try:
            file_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save resume to database",
        ) from exc

    # Return response without internal file path
    return {
        "id": resume.id,
        "candidate_id": resume.candidate_id,
        "original_filename": resume.original_filename,
        "file_type": resume.file_type,
        "processing_status": resume.processing_status,
        "message": "Resume uploaded and processed successfully",
        "uploaded_at": resume.uploaded_at,
    }


def get_resumes(
    db: Session,
    skip: int = 0,
    limit: int = 100,
) -> list:
    """List all resumes."""
    repo = ResumeRepository(db)
    return repo.get_multi(skip=skip, limit=limit)


def get_resume_by_id(
    db: Session,
    resume_id: UUID,
) -> dict:
    """Get a resume by ID."""
    repo = ResumeRepository(db)
    resume = repo.get_by_id(resume_id)
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )
    return resume


def get_resume_status(
    db: Session,
    resume_id: UUID,
) -> dict:
    """Get the processing status of a resume."""
    repo = ResumeRepository(db)
    resume = repo.get_by_id(resume_id)
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )
    return {
        "id": resume.id,
        "processing_status": resume.processing_status,
        "updated_at": resume.updated_at,
    }


def delete_resume(
    db: Session,
    resume_id: UUID,
) -> None:
    """Delete a resume and its associated file."""
    repo = ResumeRepository(db)
    resume = repo.get_by_id(resume_id)
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found",
        )

    # Delete the stored file
    try:
        file_path = Path(resume.file_path)
        if file_path.exists():
            file_path.unlink()
    except OSError:
        pass  # File deletion failure shouldn't block DB deletion

    # Delete from database (cascade will handle applications)
    repo.delete(str(resume.id))
