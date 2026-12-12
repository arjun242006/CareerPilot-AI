"""
Resume API endpoints for uploading, parsing, and managing resumes.
"""
import os
import shutil
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.config import settings
from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.resume import Resume, ParsedResumeData
from app.schemas.resume import (
    ResumeUploadResponse,
    ResumeResponse,
    ResumeListResponse,
    ResumeWithParsedData,
    ParsedResumeResponse,
    ResumeStatus
)
from app.services.resume_parser import ResumeParser, ResumeParserError

router = APIRouter(prefix="/resumes", tags=["resumes"])

# Initialize parser
resume_parser = ResumeParser()

# Allowed file types and max size (10MB)
ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

# Upload directory
UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


def validate_file(file: UploadFile) -> None:
    """Validate uploaded file."""
    # Check file extension
    ext = file.filename.split(".")[-1].lower() if file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
        )

    # Check file size (read first chunk to check)
    file.file.seek(0, 2)  # Seek to end
    size = file.file.tell()
    file.file.seek(0)  # Reset to beginning

    if size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File too large. Maximum size: {MAX_FILE_SIZE // (1024*1024)} MB"
        )

    if size == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file not allowed"
        )


def save_upload_file(file: UploadFile, user_id: int) -> tuple[str, str, int]:
    """Save uploaded file and return filepath, file_type, and file_size."""
    ext = file.filename.split(".")[-1].lower()
    file_type = ext
    file_size = 0

    # Create user-specific directory
    user_dir = os.path.join(UPLOAD_DIR, str(user_id))
    os.makedirs(user_dir, exist_ok=True)

    # Generate unique filename
    import uuid
    unique_filename = f"{uuid.uuid4()}.{ext}"
    file_path = os.path.join(user_dir, unique_filename)

    # Save file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Get file size
    file_size = os.path.getsize(file_path)

    return file_path, file_type, file_size


@router.post("/upload", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Upload a resume file (PDF or DOCX) for parsing. Deletes old resumes for the user.
    """
    # Validate file
    validate_file(file)

    # Delete existing resumes and structured parsed data for this user
    old_resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    for old in old_resumes:
        db.query(ParsedResumeData).filter(ParsedResumeData.resume_id == old.id).delete()
        db.delete(old)
    db.commit()

    # Save file
    file_path, file_type, file_size = save_upload_file(file, current_user.id)

    # Create resume record
    resume = Resume(
        user_id=current_user.id,
        filename=file.filename,
        file_type=file_type,
        file_size=file_size,
        status=ResumeStatus.PENDING
    )

    db.add(resume)
    db.commit()
    db.refresh(resume)

    # Start async parsing (in background)
    # For now, parse synchronously - in production use Celery or similar
    try:
        resume.status = ResumeStatus.PROCESSING
        db.commit()

        # Read file content for parsing
        with open(file_path, "rb") as f:
            file_content = f.read()

        # Parse resume
        parsed_data = resume_parser.parse_resume(file_content, file_type)

        # Update resume with raw text
        resume.raw_text = parsed_data.get("raw_text")
        resume.parsed_data = parsed_data
        resume.status = ResumeStatus.COMPLETED

        # Create structured parsed data
        personal_info = parsed_data.get("personal_info", {})
        structured_data = ParsedResumeData(
            resume_id=resume.id,
            full_name=personal_info.get("full_name"),
            email=personal_info.get("email"),
            phone=personal_info.get("phone"),
            location=personal_info.get("location"),
            linkedin=personal_info.get("linkedin"),
            github=personal_info.get("github"),
            portfolio=personal_info.get("portfolio"),
            summary=personal_info.get("summary"),
            technical_skills=parsed_data.get("technical_skills"),
            soft_skills=parsed_data.get("soft_skills"),
            languages=parsed_data.get("languages"),
            frameworks=parsed_data.get("frameworks"),
            tools=parsed_data.get("tools"),
            education=parsed_data.get("education"),
            experience=parsed_data.get("experience"),
            projects=parsed_data.get("projects"),
            certifications=parsed_data.get("certifications")
        )

        db.add(structured_data)
        db.commit()

    except ResumeParserError as e:
        resume.status = ResumeStatus.FAILED
        resume.error_message = str(e)
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Resume parsing failed: {str(e)}"
        )
    except Exception as e:
        resume.status = ResumeStatus.FAILED
        resume.error_message = f"Unexpected error: {str(e)}"
        db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Resume processing failed"
        )

    return ResumeUploadResponse(
        id=resume.id,
        filename=resume.filename,
        file_type=resume.file_type,
        file_size=resume.file_size,
        status=resume.status,
        message="Resume uploaded and parsed successfully"
    )


@router.get("", response_model=ResumeListResponse)
def list_resumes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 20
):
    """
    List all resumes for the current user.
    """
    resumes = db.query(Resume).filter(
        Resume.user_id == current_user.id
    ).order_by(Resume.created_at.desc()).offset(skip).limit(limit).all()

    total = db.query(func.count(Resume.id)).filter(
        Resume.user_id == current_user.id
    ).scalar()

    return ResumeListResponse(
        resumes=[ResumeResponse.model_validate(r) for r in resumes],
        total=total
    )


@router.get("/{resume_id}", response_model=ResumeWithParsedData)
def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific resume with parsed data.
    """
    import logging
    logger = logging.getLogger(__name__)

    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Get structured parsed data if available
    parsed_data = None
    if resume.parsed_data_structured:
        structured = resume.parsed_data_structured
        try:
            parsed_data = ParsedResumeResponse(
                id=structured.id,
                resume_id=structured.resume_id,
                personal_info={
                    "full_name": structured.full_name,
                    "email": structured.email,
                    "phone": structured.phone,
                    "location": structured.location,
                    "linkedin": structured.linkedin,
                    "github": structured.github,
                    "portfolio": structured.portfolio,
                    "summary": structured.summary
                } if structured.full_name or structured.email else None,
                technical_skills=structured.technical_skills,
                soft_skills=structured.soft_skills,
                languages=structured.languages,
                frameworks=structured.frameworks,
                tools=structured.tools,
                education=structured.education,
                experience=structured.experience,
                projects=structured.projects,
                certifications=structured.certifications,
                created_at=structured.created_at,
                updated_at=structured.updated_at
            )
        except Exception as e:
            logger.error(f"Error creating ParsedResumeResponse: {e}")
            logger.error(f"Structured data: education={structured.education}, experience={structured.experience}, projects={structured.projects}, certifications={structured.certifications}")
            raise

    return ResumeWithParsedData(
        **ResumeResponse.model_validate(resume).model_dump(),
        parsed_data=parsed_data
    )


@router.delete("/{resume_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a resume and its associated file.
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Delete file if exists
    if resume.filename:
        # We need to find the actual file path
        user_dir = os.path.join(UPLOAD_DIR, str(current_user.id))
        # Since we used UUID for filename, we'd need to track it
        # For now, we'll skip file deletion and just delete DB records

    # Delete structured data (cascade should handle this, but explicit is safer)
    db.query(ParsedResumeData).filter(ParsedResumeData.resume_id == resume_id).delete()

    # Delete resume
    db.delete(resume)
    db.commit()

    return None


@router.post("/{resume_id}/reparse", response_model=ResumeUploadResponse)
async def reparse_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Re-parse an existing resume (useful if parsing logic was updated).
    """
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()

    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )

    # Find and read the original file
    user_dir = os.path.join(UPLOAD_DIR, str(current_user.id))
    # We don't have the original file path stored, so this is a limitation
    # In production, store the file path in the Resume model

    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Re-parsing requires original file path storage (not implemented in MVP)"
    )


@router.get("/stats/summary")
def get_resume_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get summary statistics for user's resumes.
    """
    total = db.query(func.count(Resume.id)).filter(
        Resume.user_id == current_user.id
    ).scalar()

    completed = db.query(func.count(Resume.id)).filter(
        Resume.user_id == current_user.id,
        Resume.status == ResumeStatus.COMPLETED
    ).scalar()

    failed = db.query(func.count(Resume.id)).filter(
        Resume.user_id == current_user.id,
        Resume.status == ResumeStatus.FAILED
    ).scalar()

    pending = db.query(func.count(Resume.id)).filter(
        Resume.user_id == current_user.id,
        Resume.status.in_([ResumeStatus.PENDING, ResumeStatus.PROCESSING])
    ).scalar()

    # Get unique skills across all resumes
    all_technical_skills = set()
    all_soft_skills = set()

    parsed_data_list = db.query(ParsedResumeData).join(Resume).filter(
        Resume.user_id == current_user.id
    ).all()

    for pd in parsed_data_list:
        if pd.technical_skills:
            all_technical_skills.update(pd.technical_skills)
        if pd.soft_skills:
            all_soft_skills.update(pd.soft_skills)

    return {
        "total_resumes": total,
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "unique_technical_skills": len(all_technical_skills),
        "unique_soft_skills": len(all_soft_skills),
        "top_technical_skills": list(all_technical_skills)[:20],
        "top_soft_skills": list(all_soft_skills)[:10]
    }