import fitz
from pathlib import Path
from uuid import uuid4

from app.core.config import MAX_PDF_PAGES, MAX_UPLOAD_MB, UPLOAD_DIR


class ResumeValidationError(ValueError):
    pass


class ResumeService:
    def __init__(self):
        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    def validate_and_extract(self, filename: str, content_type: str, data: bytes) -> tuple[str, str]:
        if not filename.lower().endswith(".pdf"):
            raise ResumeValidationError("Only PDF resumes are accepted.")
        if content_type not in ("application/pdf", "application/x-pdf"):
            raise ResumeValidationError("The uploaded file must use the PDF MIME type.")
        if len(data) > MAX_UPLOAD_MB * 1024 * 1024:
            raise ResumeValidationError(f"The PDF exceeds the {MAX_UPLOAD_MB} MB maximum.")
        if len(data) < 5 or not data.startswith(b"%PDF-"):
            raise ResumeValidationError("The file signature does not identify it as a valid PDF.")

        safe_name = f"{uuid4().hex}.pdf"
        storage_path = UPLOAD_DIR / safe_name
        try:
            document = fitz.open(stream=data, filetype="pdf")
            if document.page_count > MAX_PDF_PAGES:
                raise ResumeValidationError(f"The PDF exceeds the {MAX_PDF_PAGES}-page limit.")
            text = "\n".join(page.get_text("text") for page in document)
            document.close()
        except ResumeValidationError:
            raise
        except Exception as exc:
            raise ResumeValidationError("The PDF could not be opened. It may be damaged or password-protected.") from exc

        if len(text.strip()) < 40:
            raise ResumeValidationError("No selectable text was found. Image-only PDFs and OCR-only documents are not supported.")

        storage_path.write_bytes(data)
        return safe_name, text.strip()
