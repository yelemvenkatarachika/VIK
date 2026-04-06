import io
import docx
from pdfminer.high_level import extract_text

def parse_pdf(file_bytes: bytes) -> str:
    """Extracts text from a PDF file."""
    return extract_text(io.BytesIO(file_bytes))

def parse_docx(file_bytes: bytes) -> str:
    """Extracts text from a DOCX file."""
    doc = docx.Document(io.BytesIO(file_bytes))
    return "\n".join([para.text for para in doc.paragraphs])
