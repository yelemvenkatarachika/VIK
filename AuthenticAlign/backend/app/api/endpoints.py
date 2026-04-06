from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from ..services.parser import parse_pdf, parse_docx
from ..services.analyzer import analyze_resume_alignment
from ..models.schemas import DiagnosticResponse
import io

router = APIRouter()

@router.post("/analyze", response_model=DiagnosticResponse)
async def analyze_document(
    file: UploadFile = File(...),
    jd_text: str = Form(...)
):
    content = await file.read()
    
    # Extract text primarily
    if file.filename.lower().endswith('.pdf'):
        try:
            resume_text = parse_pdf(content)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"PDF Parsing error: {str(e)}")
    elif file.filename.lower().endswith('.docx'):
        try:
            resume_text = parse_docx(content)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"DOCX Parsing error: {str(e)}")
    elif file.filename.lower().endswith('.txt'):
        resume_text = content.decode('utf-8')
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Use PDF, DOCX, or TXT.")

    if not resume_text.strip():
        raise HTTPException(status_code=400, detail="Could not extract text from document.")

    # Call AI diagnostic engine
    result = analyze_resume_alignment(resume_text, jd_text)
    
    return result

@router.get("/health")
def health_check():
    return {"status": "System Operational", "engine": "AuthenticAlign"}
