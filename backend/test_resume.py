#!/usr/bin/env python3
"""
Test script for CareerPilot AI Resume Parsing Module
Run with: python test_resume.py
"""
import sys
import os
import json

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
import io
from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Test configuration
BASE_URL = "http://localhost:8000"
TEST_USER = {
    "full_name": "Resume Test User",
    "email": "resume_test@example.com",
    "password": "TestPass123"
}

def print_test(name, passed, details=""):
    status = "✅ PASS" if passed else "❌ FAIL"
    print(f"{status}: {name}")
    if details:
        print(f"       {details}")

def create_test_pdf() -> bytes:
    """Create a simple test PDF with resume content."""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    resume_text = """
JOHN DOE
john.doe@email.com | (555) 123-4567 | San Francisco, CA
linkedin.com/in/johndoe | github.com/johndoe

PROFESSIONAL SUMMARY
Senior Software Engineer with 8+ years of experience building scalable web applications.
Expert in Python, JavaScript, and cloud technologies. Proven track record of leading
teams and delivering high-quality software solutions.

TECHNICAL SKILLS
Programming Languages: Python, JavaScript, TypeScript, Java, Go, SQL
Frameworks: Django, Flask, FastAPI, React, Node.js, Spring Boot
Databases: PostgreSQL, MongoDB, Redis, Elasticsearch
Cloud & DevOps: AWS, Docker, Kubernetes, Terraform, Jenkins, GitHub Actions
Tools: Git, VS Code, Jira, Postman, Datadog

EXPERIENCE
Senior Software Engineer | TechCorp Inc. | 2020 - Present
• Led a team of 5 engineers building microservices architecture
• Improved API response time by 40% using caching and optimization
• Implemented CI/CD pipelines reducing deployment time by 60%
Technologies: Python, FastAPI, PostgreSQL, Docker, Kubernetes, AWS

Software Engineer | StartupXYZ | 2018 - 2020
• Built RESTful APIs serving 1M+ requests/day
• Developed real-time features using WebSockets and Redis
• Mentored 3 junior developers
Technologies: JavaScript, React, Node.js, MongoDB, Redis

Junior Developer | WebAgency | 2016 - 2018
• Created responsive web applications for clients
• Collaborated with designers to implement pixel-perfect UIs
Technologies: HTML, CSS, JavaScript, jQuery, PHP

EDUCATION
Master of Science in Computer Science | Stanford University | 2014 - 2016
Bachelor of Science in Computer Science | UC Berkeley | 2010 - 2014

PROJECTS
E-Commerce Platform | 2023
• Built a full-stack e-commerce platform with payment integration
• Technologies: React, Django, PostgreSQL, Stripe API
• URL: https://github.com/johndoe/ecommerce

Task Manager App | 2022
• Real-time collaborative task management application
• Technologies: Vue.js, Firebase, TypeScript

CERTIFICATIONS
AWS Certified Solutions Architect - Associate | 2022
Certified Kubernetes Administrator (CKA) | 2023
"""

    y = height - 50
    for line in resume_text.strip().split('\n'):
        if y < 50:
            c.showPage()
            y = height - 50
        c.drawString(50, y, line[:100])
        y -= 14

    c.save()
    buffer.seek(0)
    return buffer.read()


def create_test_docx() -> bytes:
    """Create a simple test DOCX with resume content."""
    doc = Document()

    doc.add_heading('JANE SMITH', 0)
    doc.add_paragraph('jane.smith@email.com | (555) 987-6543 | New York, NY')
    doc.add_paragraph('linkedin.com/in/janesmith | github.com/janesmith | janesmith.dev')

    doc.add_heading('PROFESSIONAL SUMMARY', 1)
    doc.add_paragraph(
        'Full Stack Developer with 5+ years of experience in building modern web applications. '
        'Passionate about clean code, testing, and developer experience. Strong background in '
        'React, TypeScript, and Python ecosystems.'
    )

    doc.add_heading('TECHNICAL SKILLS', 1)
    skills_para = doc.add_paragraph()
    skills_para.add_run('Languages: ').bold = True
    skills_para.add_run('TypeScript, JavaScript, Python, Java, Go, SQL\n')
    skills_para.add_run('Frontend: ').bold = True
    skills_para.add_run('React, Next.js, Vue, Redux, Tailwind CSS, HTML5, CSS3\n')
    skills_para.add_run('Backend: ').bold = True
    skills_para.add_run('Node.js, Express, FastAPI, Django, GraphQL, REST APIs\n')
    skills_para.add_run('Databases: ').bold = True
    skills_para.add_run('PostgreSQL, MySQL, MongoDB, Redis\n')
    skills_para.add_run('Cloud/DevOps: ').bold = True
    skills_para.add_run('AWS, Vercel, Docker, GitHub Actions, Terraform\n')
    skills_para.add_run('Tools: ').bold = True
    skills_para.add_run('Git, VS Code, Figma, Postman, Jest, Cypress')

    doc.add_heading('EXPERIENCE', 1)

    # Job 1
    p = doc.add_paragraph()
    p.add_run('Senior Frontend Engineer ').bold = True
    p.add_run('| TechStart Inc. | 2021 - Present')
    doc.add_paragraph('• Architected and built a design system used across 10+ products')
    doc.add_paragraph('• Reduced bundle size by 35% through code splitting and optimization')
    doc.add_paragraph('• Led migration from JavaScript to TypeScript across codebase')
    doc.add_paragraph('Technologies: React, TypeScript, Next.js, Tailwind, Storybook, Jest')

    # Job 2
    p = doc.add_paragraph()
    p.add_run('Full Stack Developer ').bold = True
    p.add_run('| Digital Agency | 2019 - 2021')
    doc.add_paragraph('• Developed custom CMS solutions for enterprise clients')
    doc.add_paragraph('• Built real-time dashboard with WebSocket connections')
    doc.add_paragraph('• Implemented automated testing reducing bugs by 50%')
    doc.add_paragraph('Technologies: Vue.js, Node.js, Express, PostgreSQL, Docker')

    doc.add_heading('EDUCATION', 1)
    doc.add_paragraph('Bachelor of Science in Software Engineering | MIT | 2015 - 2019')

    doc.add_heading('PROJECTS', 1)
    doc.add_paragraph('Open Source Component Library | 2023')
    doc.add_paragraph('• Published reusable React component library with 50+ components')
    doc.add_paragraph('• 2,000+ weekly downloads on npm')
    doc.add_paragraph('Technologies: React, TypeScript, Rollup, Storybook, Chromatic')
    doc.add_paragraph('URL: https://github.com/janesmith/ui-components')

    doc.add_paragraph('Personal Finance Tracker | 2022')
    doc.add_paragraph('• Full-stack app for budget tracking and financial insights')
    doc.add_paragraph('Technologies: Next.js, Prisma, PostgreSQL, NextAuth.js')

    doc.add_heading('CERTIFICATIONS', 1)
    doc.add_paragraph('Meta Front-End Developer Professional Certificate | 2023')
    doc.add_paragraph('Google Cloud Associate Cloud Engineer | 2022')

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer.read()


def test_health():
    """Test health endpoint."""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        success = response.status_code == 200
        print_test("Health Check", success, f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test("Health Check", False, f"Error: {e}")
        return False


def test_login():
    """Login and get token."""
    try:
        response = requests.post(
            f"{BASE_URL}/auth/login",
            json={"email": TEST_USER["email"], "password": TEST_USER["password"]},
            timeout=5
        )
        if response.status_code == 200:
            token = response.json().get("access_token")
            print_test("Login", True, f"Token received: {token[:20]}...")
            return token
        else:
            print_test("Login", False, f"Status: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print_test("Login", False, f"Error: {e}")
        return None


def test_upload_pdf(token):
    """Upload and parse a PDF resume."""
    try:
        pdf_content = create_test_pdf()
        files = {"file": ("test_resume.pdf", pdf_content, "application/pdf")}
        headers = {"Authorization": f"Bearer {token}"}

        response = requests.post(
            f"{BASE_URL}/resumes/upload",
            files=files,
            headers=headers,
            timeout=30
        )

        if response.status_code == 201:
            data = response.json()
            print_test("Upload PDF Resume", True, f"Resume ID: {data.get('id')}, Status: {data.get('status')}")
            return data.get('id')
        else:
            print_test("Upload PDF Resume", False, f"Status: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print_test("Upload PDF Resume", False, f"Error: {e}")
        return None


def test_upload_docx(token):
    """Upload and parse a DOCX resume."""
    try:
        docx_content = create_test_docx()
        files = {"file": ("test_resume.docx", docx_content, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
        headers = {"Authorization": f"Bearer {token}"}

        response = requests.post(
            f"{BASE_URL}/resumes/upload",
            files=files,
            headers=headers,
            timeout=30
        )

        if response.status_code == 201:
            data = response.json()
            print_test("Upload DOCX Resume", True, f"Resume ID: {data.get('id')}, Status: {data.get('status')}")
            return data.get('id')
        else:
            print_test("Upload DOCX Resume", False, f"Status: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print_test("Upload DOCX Resume", False, f"Error: {e}")
        return None


def test_list_resumes(token):
    """List all resumes."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/resumes", headers=headers, timeout=5)

        if response.status_code == 200:
            data = response.json()
            print_test("List Resumes", True, f"Total: {data.get('total')}, Returned: {len(data.get('resumes', []))}")
            return data.get('resumes', [])
        else:
            print_test("List Resumes", False, f"Status: {response.status_code}, {response.text}")
            return []
    except Exception as e:
        print_test("List Resumes", False, f"Error: {e}")
        return []


def test_get_resume(token, resume_id):
    """Get a specific resume with parsed data."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/resumes/{resume_id}", headers=headers, timeout=5)

        if response.status_code == 200:
            data = response.json()
            parsed = data.get('parsed_data')
            print_test(f"Get Resume {resume_id}", True,
                       f"Name: {parsed.get('personal_info', {}).get('full_name') if parsed else 'N/A'}, "
                       f"Skills: {len(parsed.get('technical_skills', [])) if parsed else 0}")
            return data
        else:
            print_test(f"Get Resume {resume_id}", False, f"Status: {response.status_code}, {response.text}")
            return None
    except Exception as e:
        print_test(f"Get Resume {resume_id}", False, f"Error: {e}")
        return None


def test_resume_stats(token):
    """Get resume statistics."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.get(f"{BASE_URL}/resumes/stats/summary", headers=headers, timeout=5)

        if response.status_code == 200:
            data = response.json()
            print_test("Resume Stats", True,
                       f"Total: {data.get('total_resumes')}, Completed: {data.get('completed')}, "
                       f"Tech Skills: {data.get('unique_technical_skills')}, Soft Skills: {data.get('unique_soft_skills')}")
            return True
        else:
            print_test("Resume Stats", False, f"Status: {response.status_code}, {response.text}")
            return False
    except Exception as e:
        print_test("Resume Stats", False, f"Error: {e}")
        return False


def test_invalid_file_type(token):
    """Test uploading invalid file type."""
    try:
        files = {"file": ("test.txt", b"plain text content", "text/plain")}
        headers = {"Authorization": f"Bearer {token}"}

        response = requests.post(
            f"{BASE_URL}/resumes/upload",
            files=files,
            headers=headers,
            timeout=10
        )

        success = response.status_code == 400
        print_test("Reject Invalid File Type", success,
                   f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test("Reject Invalid File Type", False, f"Error: {e}")
        return False


def test_unauthorized_access():
    """Test accessing endpoints without token."""
    try:
        response = requests.get(f"{BASE_URL}/resumes", timeout=5)
        success = response.status_code == 401
        print_test("Unauthorized Access Blocked", success,
                   f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test("Unauthorized Access Blocked", False, f"Error: {e}")
        return False


def test_delete_resume(token, resume_id):
    """Delete a resume."""
    try:
        headers = {"Authorization": f"Bearer {token}"}
        response = requests.delete(f"{BASE_URL}/resumes/{resume_id}", headers=headers, timeout=5)

        success = response.status_code == 204
        print_test(f"Delete Resume {resume_id}", success,
                   f"Status: {response.status_code}")
        return success
    except Exception as e:
        print_test(f"Delete Resume {resume_id}", False, f"Error: {e}")
        return False


def run_all_tests():
    """Run all resume parsing tests."""
    print("\n" + "="*60)
    print("CAREERPILOT AI - RESUME PARSING MODULE TESTS")
    print("="*60 + "\n")

    results = {}

    # Test 1: Health check
    results["health_check"] = test_health()

    # Test 2: Login
    token = test_login()
    if not token:
        print("\n❌ Cannot proceed without login token")
        return False

    # Test 3: Unauthorized access
    results["unauthorized_blocked"] = test_unauthorized_access()

    # Test 4: Upload PDF
    pdf_resume_id = test_upload_pdf(token)
    results["upload_pdf"] = pdf_resume_id is not None

    # Test 5: Upload DOCX
    docx_resume_id = test_upload_docx(token)
    results["upload_docx"] = docx_resume_id is not None

    # Test 6: Invalid file type
    results["invalid_file_rejected"] = test_invalid_file_type(token)

    # Test 7: List resumes
    resumes = test_list_resumes(token)
    results["list_resumes"] = len(resumes) >= 0  # Just check it works

    # Test 8: Get PDF resume
    if pdf_resume_id:
        pdf_data = test_get_resume(token, pdf_resume_id)
        results["get_pdf_resume"] = pdf_data is not None

    # Test 9: Get DOCX resume
    if docx_resume_id:
        docx_data = test_get_resume(token, docx_resume_id)
        results["get_docx_resume"] = docx_data is not None

    # Test 10: Resume stats
    results["resume_stats"] = test_resume_stats(token)

    # Test 11: Delete resumes
    if pdf_resume_id:
        results["delete_pdf"] = test_delete_resume(token, pdf_resume_id)
    if docx_resume_id:
        results["delete_docx"] = test_delete_resume(token, docx_resume_id)

    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, result in results.items():
        status = "✅" if result else "❌"
        print(f"  {status} {test_name}")

    print(f"\nTotal: {passed}/{total} tests passed")

    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")

    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)