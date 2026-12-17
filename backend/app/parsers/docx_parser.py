import docx
import io


class DOCXParseError(Exception):
    """Base exception for DOCX parsing errors."""
    pass


class EmptyDOCXError(DOCXParseError):
    """Raised when a DOCX has no extractable text."""
    pass


class CorruptedDOCXError(DOCXParseError):
    """Raised when a DOCX is corrupted or cannot be opened."""
    pass


def validate_docx_file(file_content: bytes) -> None:
    """Validate that the file content is a valid DOCX file."""
    if not file_content:
        raise DOCXParseError("Empty file provided")
    # DOCX files are ZIP archives starting with PK
    if not file_content.startswith(b"PK"):
        raise DOCXParseError("File does not appear to be a valid DOCX document")


def extract_docx_text(file_content: bytes) -> dict:
    """
    Extract text from a DOCX file using python-docx.

    Extracts paragraph text and table text.

    Returns a dict with:
        - text: extracted text content
        - paragraph_count: number of paragraphs
        - table_count: number of tables

    Raises:
        EmptyDOCXError: if no text could be extracted
        CorruptedDOCXError: if the DOCX cannot be opened
        DOCXParseError: for other parsing errors
    """
    validate_docx_file(file_content)

    try:
        doc = docx.Document(io.BytesIO(file_content))
    except Exception as exc:
        raise CorruptedDOCXError(f"Cannot open DOCX: {exc}") from exc

    try:
        text_parts = []

        # Extract paragraph text
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract table text
        table_count = len(doc.tables)
        for table in doc.tables:
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    text_parts.append(" | ".join(row_text))

        extracted_text = "\n".join(text_parts).strip()

        if not extracted_text:
            raise EmptyDOCXError("DOCX contains no extractable text content")

        return {
            "text": extracted_text,
            "paragraph_count": len(doc.paragraphs),
            "table_count": table_count,
        }

    except EmptyDOCXError:
        raise
    except Exception as exc:
        raise DOCXParseError(f"Error extracting text from DOCX: {exc}") from exc
