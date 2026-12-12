from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    file_type = Column(String(50), nullable=False)  # pdf, docx
    file_size = Column(Integer, nullable=False)
    raw_text = Column(Text, nullable=True)

    # Parsed data stored as JSON
    parsed_data = Column(JSON, nullable=True)

    # Status tracking
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationship
    user = relationship("User", backref="resumes")
    parsed_data_structured = relationship("ParsedResumeData", back_populates="resume", uselist=False)

    def __repr__(self):
        return f"<Resume(id={self.id}, filename={self.filename}, user_id={self.user_id})>"


class ParsedResumeData(Base):
    """Separate table for structured parsed resume data for easier querying"""
    __tablename__ = "parsed_resume_data"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False, unique=True, index=True)

    # Personal info
    full_name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    linkedin = Column(String(255), nullable=True)
    github = Column(String(255), nullable=True)
    portfolio = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)

    # Skills (stored as JSON array)
    technical_skills = Column(JSON, nullable=True)
    soft_skills = Column(JSON, nullable=True)
    languages = Column(JSON, nullable=True)
    frameworks = Column(JSON, nullable=True)
    tools = Column(JSON, nullable=True)

    # Education (stored as JSON array)
    education = Column(JSON, nullable=True)

    # Experience (stored as JSON array)
    experience = Column(JSON, nullable=True)

    # Projects (stored as JSON array)
    projects = Column(JSON, nullable=True)

    # Certifications
    certifications = Column(JSON, nullable=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationship
    resume = relationship("Resume", back_populates="parsed_data_structured")

    def __repr__(self):
        return f"<ParsedResumeData(id={self.id}, resume_id={self.resume_id}, name={self.full_name})>"