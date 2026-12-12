"""
Resume parsing service for extracting text and structured data from PDF and DOCX files.
"""
import re
import io
import json
import logging
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime
from pathlib import Path

# PDF parsing
try:
    import pdfplumber
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# DOCX parsing
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

logger = logging.getLogger(__name__)


class ResumeParserError(Exception):
    """Custom exception for resume parsing errors."""
    pass


class ResumeParser:
    """Service for parsing resume files and extracting structured information."""

    # Common skill keywords for extraction
    TECHNICAL_SKILLS = [
        # Programming languages
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "perl", "bash",
        "powershell", "sql", "html", "css", "sass", "less",
        # Frameworks
        "react", "angular", "vue", "svelte", "next.js", "nuxt", "django", "flask",
        "fastapi", "spring", "spring boot", "express", "nestjs", "laravel", "rails",
        "asp.net", "node.js", "deno", "bun",
        # Databases
        "postgresql", "mysql", "mongodb", "redis", "elasticsearch", "cassandra",
        "dynamodb", "sqlite", "oracle", "sql server", "mariadb", "neo4j",
        # Cloud & DevOps
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "terraform",
        "ansible", "jenkins", "gitlab ci", "github actions", "circleci", "travis",
        "prometheus", "grafana", "elk", "datadog", "new relic",
        # Tools
        "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
        "vscode", "intellij", "eclipse", "vim", "emacs", "postman", "swagger",
        # Data Science & ML
        "tensorflow", "pytorch", "keras", "scikit-learn", "pandas", "numpy",
        "matplotlib", "seaborn", "plotly", "jupyter", "hugging face", "langchain",
        # Other
        "rest api", "graphql", "grpc", "microservices", "ci/cd", "tdd", "bdd",
        "agile", "scrum", "kanban", "design patterns", "clean code", "solid"
    ]

    SOFT_SKILLS = [
        "communication", "leadership", "teamwork", "problem solving", "critical thinking",
        "adaptability", "time management", "creativity", "collaboration", "mentoring",
        "project management", "stakeholder management", "negotiation", "presentation",
        "analytical", "detail oriented", "self-motivated", "fast learner", "organized"
    ]

    PROGRAMMING_LANGUAGES = [
        "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust",
        "ruby", "php", "swift", "kotlin", "scala", "r", "matlab", "perl", "bash",
        "powershell", "sql", "html", "css", "dart", "lua", "haskell", "clojure",
        "f#", "vb.net", "objective-c", "assembly", "cobol", "fortran"
    ]

    FRAMEWORKS = [
        "react", "angular", "vue", "svelte", "next.js", "nuxt", "django", "flask",
        "fastapi", "spring", "spring boot", "express", "nestjs", "laravel", "rails",
        "asp.net", "node.js", "deno", "bun", "gin", "echo", "fiber", "actix",
        "rocket", "warp", "axum", "tower", "hyper", "tokio"
    ]

    TOOLS = [
        "git", "github", "gitlab", "bitbucket", "jira", "confluence", "slack",
        "vscode", "intellij", "eclipse", "vim", "emacs", "postman", "swagger",
        "docker", "kubernetes", "terraform", "ansible", "jenkins", "gitlab ci",
        "github actions", "circleci", "travis", "prometheus", "grafana", "elk",
        "datadog", "new relic", "nginx", "apache", "webpack", "vite", "babel",
        "eslint", "prettier", "jest", "pytest", "cypress", "playwright", "selenium"
    ]

    def __init__(self):
        if not PDF_AVAILABLE:
            logger.warning("pdfplumber not available - PDF parsing disabled")
        if not DOCX_AVAILABLE:
            logger.warning("python-docx not available - DOCX parsing disabled")

    def extract_text_from_pdf(self, file_content: bytes) -> str:
        """Extract text from PDF file."""
        if not PDF_AVAILABLE:
            raise ResumeParserError("PDF parsing not available - pdfplumber not installed")

        try:
            text_parts = []
            with pdfplumber.open(io.BytesIO(file_content)) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        text_parts.append(text)
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"PDF extraction failed: {e}")
            raise ResumeParserError(f"Failed to extract text from PDF: {str(e)}")

    def extract_text_from_docx(self, file_content: bytes) -> str:
        """Extract text from DOCX file."""
        if not DOCX_AVAILABLE:
            raise ResumeParserError("DOCX parsing not available - python-docx not installed")

        try:
            doc = Document(io.BytesIO(file_content))
            text_parts = []
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text)
            return "\n".join(text_parts)
        except Exception as e:
            logger.error(f"DOCX extraction failed: {e}")
            raise ResumeParserError(f"Failed to extract text from DOCX: {str(e)}")

    def extract_text(self, file_content: bytes, file_type: str) -> str:
        """Extract text from file based on type."""
        if file_type.lower() == "pdf":
            return self.extract_text_from_pdf(file_content)
        elif file_type.lower() in ["docx", "doc"]:
            return self.extract_text_from_docx(file_content)
        else:
            raise ResumeParserError(f"Unsupported file type: {file_type}")

    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from text."""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None

    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text."""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # US format
            r'\+?\d{1,3}[-.\s]?\d{3}[-.\s]?\d{3}[-.\s]?\d{4}',  # International
            r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}',  # Simple format
        ]
        for pattern in phone_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]
        return None

    def extract_links(self, text: str) -> Dict[str, Optional[str]]:
        """Extract LinkedIn, GitHub, and portfolio links."""
        links = {"linkedin": None, "github": None, "portfolio": None}

        linkedin_pattern = r'(?:linkedin\.com/in/|linkedin\.com/profile/|linkedin\.com/pub/)([A-Za-z0-9-]+)'
        github_pattern = r'(?:github\.com/|gitlab\.com/|bitbucket\.org/)([A-Za-z0-9-]+)'
        portfolio_pattern = r'(?:https?://)?(?:[A-Za-z0-9-]+\.)?(?:[A-Za-z0-9-]+\.(?:com|io|dev|app|me|net|org))/'

        linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
        if linkedin_match:
            links["linkedin"] = f"https://linkedin.com/in/{linkedin_match.group(1)}"

        github_match = re.search(github_pattern, text, re.IGNORECASE)
        if github_match:
            links["github"] = f"https://github.com/{github_match.group(1)}"

        # Look for personal website/portfolio
        url_pattern = r'https?://(?:[A-Za-z0-9-]+\.)+[A-Za-z]{2,}(?:/[^\s]*)?'
        urls = re.findall(url_pattern, text)
        for url in urls:
            if "linkedin" not in url.lower() and "github" not in url.lower() and "gitlab" not in url.lower():
                links["portfolio"] = url
                break

        return links

    def extract_name(self, text: str) -> Optional[str]:
        """Extract candidate name from text (usually at the top)."""
        lines = text.strip().split('\n')
        # Look at first few lines for a name
        for line in lines[:5]:
            line = line.strip()
            # Skip empty lines, emails, phones, and common headers
            if not line or '@' in line or any(c.isdigit() for c in line):
                continue
            if len(line) > 2 and len(line) < 50:
                # Check if it looks like a name (capitalized words)
                words = line.split()
                if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w):
                    # Skip common resume headers
                    if line.lower() not in ['resume', 'cv', 'curriculum vitae', 'profile', 'summary']:
                        return line
        return None

    def extract_location(self, text: str) -> Optional[str]:
        """Extract location from text."""
        # Look for city, state/country patterns
        location_patterns = [
            r'\b[A-Z][a-z]+,\s*[A-Z]{2}\b',  # City, ST
            r'\b[A-Z][a-z]+,\s*[A-Z][a-z]+\b',  # City, Country
            r'\b[A-Z][a-z]+\s+[A-Z][a-z]+,\s*[A-Z]{2}\b',  # City Name, ST
        ]
        for pattern in location_patterns:
            matches = re.findall(pattern, text)
            if matches:
                return matches[0]

        # Also check for "Location:" or "Based in:" labels
        location_labels = re.search(r'(?:location|based in|address)[:\s]+([^\n]+)', text, re.IGNORECASE)
        if location_labels:
            return location_labels.group(1).strip()

        return None

    def extract_skills(self, text: str) -> Dict[str, List[str]]:
        """Extract skills from text using keyword matching."""
        text_lower = text.lower()
        skills = {
            "technical_skills": [],
            "soft_skills": [],
            "languages": [],
            "frameworks": [],
            "tools": []
        }

        # Extract technical skills
        for skill in self.TECHNICAL_SKILLS:
            if skill.lower() in text_lower:
                skills["technical_skills"].append(skill)

        # Extract soft skills
        for skill in self.SOFT_SKILLS:
            if skill.lower() in text_lower:
                skills["soft_skills"].append(skill)

        # Extract programming languages
        for lang in self.PROGRAMMING_LANGUAGES:
            if lang.lower() in text_lower and lang not in skills["technical_skills"]:
                skills["languages"].append(lang)

        # Extract frameworks
        for fw in self.FRAMEWORKS:
            if fw.lower() in text_lower and fw not in skills["technical_skills"]:
                skills["frameworks"].append(fw)

        # Extract tools
        for tool in self.TOOLS:
            if tool.lower() in text_lower and tool not in skills["technical_skills"]:
                skills["tools"].append(tool)

        # Deduplicate
        for key in skills:
            skills[key] = list(set(skills[key]))

        return skills

    def extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information from text."""
        education = []
        lines = text.split('\n')

        # Find education section
        in_education = False
        current_entry = {}

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check for education section headers
            if any(keyword in line_lower for keyword in ['education', 'academic', 'qualification', 'degree']):
                if len(line.strip()) < 50:  # Likely a header
                    in_education = True
                    continue

            if in_education:
                # Check if we've moved to another section
                if any(keyword in line_lower for keyword in ['experience', 'work', 'employment', 'project', 'skill', 'certification']):
                    if len(line.strip()) < 50:
                        in_education = False

                # Parse education entry
                if line.strip():
                    # Look for degree patterns
                    degree_match = re.search(
                        r'(bachelor|master|phd|doctorate|associate|diploma|certificate|bs|ba|ms|ma|mba|b\.?s\.?|m\.?s\.?|ph\.?d\.?)',
                        line, re.IGNORECASE
                    )
                    if degree_match:
                        if current_entry:
                            education.append(current_entry)
                        current_entry = {
                            "degree": degree_match.group(1).upper(),
                            "institution": None,
                            "field_of_study": None,
                            "start_date": None,
                            "end_date": None,
                            "gpa": None,
                            "description": line.strip()
                        }
                    elif current_entry and not current_entry["institution"]:
                        # Next line might be institution
                        current_entry["institution"] = line.strip()
                    elif current_entry:
                        current_entry["description"] += " " + line.strip()

                # Extract dates
                date_pattern = r'(20\d{2}|19\d{2})'
                dates = re.findall(date_pattern, line)
                if dates and current_entry:
                    if not current_entry["start_date"]:
                        current_entry["start_date"] = dates[0]
                    elif len(dates) > 1 and not current_entry["end_date"]:
                        current_entry["end_date"] = dates[1]
                    elif not current_entry["end_date"] and current_entry["start_date"] != dates[0]:
                        current_entry["end_date"] = dates[0]

        if current_entry:
            education.append(current_entry)

        return education

    def extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience from text."""
        experience = []
        lines = text.split('\n')

        in_experience = False
        current_entry = {}

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check for experience section headers
            if any(keyword in line_lower for keyword in ['experience', 'work history', 'employment', 'professional experience', 'career']):
                if len(line.strip()) < 50:
                    in_experience = True
                    continue

            if in_experience:
                # Check if we've moved to another section
                if any(keyword in line_lower for keyword in ['education', 'project', 'skill', 'certification', 'award']):
                    if len(line.strip()) < 50:
                        in_experience = False

                if line.strip():
                    # Look for date patterns (e.g., "Jan 2020 - Present", "2020-2022")
                    date_patterns = [
                        r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4}\s*[-–]\s*(?:present|current|jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s*\d{4}',
                        r'\d{4}\s*[-–]\s*(?:present|current|\d{4})',
                        r'(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{4}',
                    ]

                    has_date = any(re.search(p, line, re.IGNORECASE) for p in date_patterns)

                    # If line has dates or looks like a job title/company
                    if has_date or (current_entry and not current_entry.get("company")):
                        if current_entry:
                            experience.append(current_entry)
                        current_entry = {
                            "company": None,
                            "position": None,
                            "location": None,
                            "start_date": None,
                            "end_date": None,
                            "description": "",
                            "achievements": [],
                            "technologies": []
                        }
                        # Try to parse company and position
                        parts = re.split(r'\s*[-|–|,]\s*', line.strip())
                        if len(parts) >= 2:
                            current_entry["position"] = parts[0]
                            current_entry["company"] = parts[1]
                        elif len(parts) == 1:
                            current_entry["position"] = parts[0]
                    elif current_entry:
                        current_entry["description"] += " " + line.strip()
                        # Extract achievements (bullet points)
                        if line.strip().startswith(('•', '-', '*', '►', '●')):
                            current_entry["achievements"].append(line.strip()[1:].strip())

                # Extract dates
                if current_entry:
                    date_match = re.search(r'(20\d{2}|19\d{2})\s*[-–]\s*(?:present|current|(20\d{2}|19\d{2}))', line, re.IGNORECASE)
                    if date_match:
                        current_entry["start_date"] = date_match.group(1)
                        if date_match.group(2):
                            current_entry["end_date"] = date_match.group(2)
                        else:
                            current_entry["end_date"] = "Present"

        if current_entry:
            experience.append(current_entry)

        return experience

    def extract_projects(self, text: str) -> List[Dict[str, Any]]:
        """Extract projects from text."""
        projects = []
        lines = text.split('\n')

        in_projects = False
        current_entry = {}

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check for projects section headers
            if any(keyword in line_lower for keyword in ['project', 'portfolio', 'personal project', 'side project']):
                if len(line.strip()) < 50:
                    in_projects = True
                    continue

            if in_projects:
                # Check if we've moved to another section
                if any(keyword in line_lower for keyword in ['education', 'experience', 'skill', 'certification', 'award', 'reference']):
                    if len(line.strip()) < 50:
                        in_projects = False

                if line.strip():
                    # Look for project names (often capitalized, may have tech stack)
                    if current_entry and not current_entry.get("name"):
                        current_entry["name"] = line.strip()
                    elif not current_entry:
                        current_entry = {
                            "name": line.strip(),
                            "description": "",
                            "technologies": [],
                            "start_date": None,
                            "end_date": None,
                            "url": None
                        }
                    elif current_entry:
                        current_entry["description"] += " " + line.strip()
                        # Extract technologies from project description
                        for tech in self.TECHNICAL_SKILLS + self.FRAMEWORKS + self.TOOLS:
                            if tech.lower() in line.lower() and tech not in current_entry["technologies"]:
                                current_entry["technologies"].append(tech)

                # Extract URLs
                url_match = re.search(r'https?://[^\s]+', line)
                if url_match and current_entry:
                    current_entry["url"] = url_match.group(0)

        if current_entry:
            projects.append(current_entry)

        return projects

    def extract_certifications(self, text: str) -> List[Dict[str, Any]]:
        """Extract certifications from text."""
        certifications = []
        lines = text.split('\n')

        in_certs = False

        for line in lines:
            line_lower = line.lower().strip()

            # Check for certifications section headers
            if any(keyword in line_lower for keyword in ['certification', 'certificate', 'license', 'credential']):
                if len(line.strip()) < 50:
                    in_certs = True
                    continue

            if in_certs:
                # Check if we've moved to another section
                if any(keyword in line_lower for keyword in ['education', 'experience', 'project', 'skill', 'award', 'reference']):
                    if len(line.strip()) < 50:
                        in_certs = False

                if line.strip():
                    certifications.append({
                        "name": line.strip(),
                        "issuer": None,
                        "date_obtained": None,
                        "expiry_date": None,
                        "credential_id": None,
                        "url": None
                    })

        return certifications

    def extract_summary(self, text: str) -> Optional[str]:
        """Extract professional summary/objective from text."""
        lines = text.split('\n')
        in_summary = False
        summary_lines = []

        for line in lines:
            line_lower = line.lower().strip()

            # Check for summary section headers
            if any(keyword in line_lower for keyword in ['summary', 'objective', 'profile', 'about', 'overview']):
                if len(line.strip()) < 50:
                    in_summary = True
                    continue

            if in_summary:
                # Check if we've moved to another section
                if any(keyword in line_lower for keyword in ['experience', 'education', 'skill', 'project', 'certification']):
                    if len(line.strip()) < 50:
                        break

                if line.strip():
                    summary_lines.append(line.strip())

        if summary_lines:
            return " ".join(summary_lines)
        return None

    def parse_resume(self, file_content: bytes, file_type: str) -> Dict[str, Any]:
        """Main method to parse resume and extract all structured data."""
        # Extract raw text
        raw_text = self.extract_text(file_content, file_type)

        if not raw_text or len(raw_text.strip()) < 50:
            raise ResumeParserError("Could not extract sufficient text from resume")

        # Extract all components
        parsed_data = {
            "raw_text": raw_text,
            "personal_info": {
                "full_name": self.extract_name(raw_text),
                "email": self.extract_email(raw_text),
                "phone": self.extract_phone(raw_text),
                "location": self.extract_location(raw_text),
                **self.extract_links(raw_text),
                "summary": self.extract_summary(raw_text)
            },
            **self.extract_skills(raw_text),
            "education": self.extract_education(raw_text),
            "experience": self.extract_experience(raw_text),
            "projects": self.extract_projects(raw_text),
            "certifications": self.extract_certifications(raw_text)
        }

        return parsed_data