
from pypdf import PdfReader
from io import BytesIO

MAX_RESUME_SIZE = 5 * 1024 * 1024
MAX_RESUME_CHARS = 12000


def extract_resume_text(uploaded_file):
    if uploaded_file is None:
        raise ValueError("Please upload a resume.")

    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) > MAX_RESUME_SIZE:
        raise ValueError("Resume must be smaller than 5 MB.")

    try:
        reader = PdfReader(BytesIO(file_bytes))

        if reader.is_encrypted:
            raise ValueError("Password-protected PDFs are not supported.")

        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        text = "\n".join(pages).strip()

        if not text:
            raise ValueError(
                "No readable text found. Please upload a text-based PDF."
            )

        return text[:MAX_RESUME_CHARS]

    except ValueError:
        raise
    except Exception as error:
        raise ValueError("Unable to read this PDF resume.") from error

