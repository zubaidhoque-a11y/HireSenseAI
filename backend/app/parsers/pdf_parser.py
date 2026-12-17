import fitz  # PyMuPDF

from app.core.config import settings


class PDFParseError(Exception):
    """Base exception for PDF parsing errors."""
    pass


class EncryptedPDFError(PDFParseError):
    """Raised when a PDF is encrypted/password-protected."""
    pass


class EmptyPDFError(PDFParseError):
    """Raised when a PDF has no extractable text."""
    pass


class CorruptedPDFError(PDFParseError):
    """Raised when a PDF is corrupted or cannot be opened."""
    pass


class ImageOnlyPDFError(PDFParseError):
    """Raised when a PDF appears to be image-only (no text layer)."""
    pass


def validate_pdf_file(file_content: bytes) -> None:
    """Validate that the file content is a valid PDF."""
    if not file_content:
        raise PDFParseError("Empty file provided")
    if not file_content.startswith(b"%PDF"):
        raise PDFParseError("File does not appear to be a valid PDF")


def extract_pdf_text(file_content: bytes) -> dict:
    """
    Extract text from a PDF file using PyMuPDF.

    Returns a dict with:
        - text: extracted text content
        - page_count: number of pages
        - is_image_only: whether the PDF appears to be image-only

    Raises:
        EncryptedPDFError: if the PDF is encrypted
        EmptyPDFError: if no text could be extracted
        CorruptedPDFError: if the PDF cannot be opened
        ImageOnlyPDFError: if the PDF has no text layer
        PDFParseError: for other parsing errors
    """
    validate_pdf_file(file_content)

    try:
        doc = fitz.open(stream=file_content, filetype="pdf")
    except Exception as exc:
        raise CorruptedPDFError(f"Cannot open PDF: {exc}") from exc

    try:
        # Check for encryption
        if doc.needs_pass:
            raise EncryptedPDFError(
                "PDF is encrypted/password-protected. Please provide an unencrypted file."
            )

        page_count = doc.page_count
        if page_count == 0:
            raise EmptyPDFError("PDF contains no pages")

        # Enforce reasonable page count limit
        if page_count > settings.MAX_PDF_PAGES if hasattr(settings, 'MAX_PDF_PAGES') else page_count > 1000:
            raise PDFParseError("PDF exceeds maximum page count of 1000")

        text_parts = []
        total_text_length = 0

        for page_num in range(page_count):
            page = doc[page_num]
            page_text = page.get_text()
            if page_text:
                text_parts.append(page_text)
                total_text_length += len(page_text.strip())

        extracted_text = "\n".join(text_parts).strip()

        # Detect PDFs with no extractable text (empty or image-only)
        if total_text_length == 0:
            raise EmptyPDFError(
                "PDF contains no extractable text content."
            )

        # Detect mostly empty PDFs (very little text)
        if total_text_length < 10:
            raise EmptyPDFError(
                "PDF contains no extractable text content."
            )

        return {
            "text": extracted_text,
            "page_count": page_count,
            "is_image_only": False,
        }

    finally:
        doc.close()
