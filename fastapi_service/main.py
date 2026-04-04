"""
FastAPI microservice for resume analysis.
"""

import logging
import os
import tempfile
from pathlib import Path
from typing import List

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from resume_parser import extract_text
from scorer import calculate_score
from skill_extractor import extract_skills

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="AI Resume Analyzer API",
    description="Microservice for analyzing resumes and extracting skills",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # lock down in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalysisResponse(BaseModel):
    skills: List[str]
    score: int
    message: str = "Analysis completed successfully"


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str


@app.get("/", response_model=HealthResponse)
async def root():
    return {
        "status": "running",
        "service": "AI Resume Analyzer",
        "version": "1.0.0"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return {
        "status": "healthy",
        "service": "AI Resume Analyzer",
        "version": "1.0.0"
    }


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_resume(file: UploadFile = File(...)):
    """
    Accept a PDF/DOCX resume, extract text, detect skills, and calculate score.
    """
    temp_file_path = None

    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="File name is missing."
            )

        # Validate by file extension instead of content-type
        # because requests may send application/octet-stream.
        file_extension = Path(file.filename).suffix.lower()
        allowed_extensions = {".pdf", ".docx"}

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only PDF and DOCX files are allowed."
            )

        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=file_extension
        ) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        logger.info("Saved temp file: %s", temp_file_path)

        # Extract text
        resume_text = extract_text(temp_file_path)

        if not resume_text or not resume_text.strip():
            raise HTTPException(
                status_code=400,
                detail="Could not extract text from resume. File may be empty or corrupted."
            )

        logger.info("Text extracted successfully. Length=%s", len(resume_text))

        # Extract skills
        skills = extract_skills(resume_text)
        logger.info("Skills extracted: %s", skills)

        # Score resume
        score = calculate_score(skills)
        logger.info("Score calculated: %s", score)

        return {
            "skills": skills,
            "score": score,
            "message": "Analysis completed successfully"
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Error analyzing resume")
        raise HTTPException(
            status_code=500,
            detail=f"Error analyzing resume: {str(e)}"
        )

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
                logger.info("Temporary file removed: %s", temp_file_path)
            except Exception as cleanup_error:
                logger.warning("Could not remove temp file: %s", cleanup_error)


@app.post("/extract-text")
async def extract_resume_text(file: UploadFile = File(...)):
    """
    Utility endpoint to extract raw text from a resume.
    """
    temp_file_path = None

    try:
        if not file.filename:
            raise HTTPException(status_code=400, detail="File name is missing.")

        file_extension = Path(file.filename).suffix.lower()
        allowed_extensions = {".pdf", ".docx"}

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail="Invalid file type. Only PDF and DOCX files are allowed."
            )

        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_file_path = temp_file.name

        text = extract_text(temp_file_path)

        return {
            "text": text,
            "length": len(text)
        }

    except HTTPException:
        raise

    except Exception as e:
        logger.exception("Error extracting text")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8001,
        reload=True,
        log_level="info"
    )