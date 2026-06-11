import re
import json

from pypdf import PdfReader
from docx import Document
from PIL import Image
import pytesseract

from app.utils.text_cleaner import clean_resume_text, normalize_text_for_matching
from app.services.skill_mapper_service import (
    build_semantic_profile,
    extract_mapped_skills,
)


# If OCR gives error on Windows, uncomment and update this path:
# pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_from_pdf(file_path: str) -> str:
    text = ""

    reader = PdfReader(file_path)

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return clean_resume_text(text)


def extract_text_from_docx(file_path: str) -> str:
    document = Document(file_path)

    text_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text:
            text_parts.append(paragraph.text)

    # Extract text from tables also
    for table in document.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    text_parts.append(cell.text)

    return clean_resume_text("\n".join(text_parts))


def extract_text_from_image(file_path: str) -> str:
    image = Image.open(file_path)
    text = pytesseract.image_to_string(image)

    return clean_resume_text(text)


def extract_resume_text(file_path: str, file_type: str) -> str:
    file_type = file_type.upper()

    if file_type == "PDF":
        return extract_text_from_pdf(file_path)

    if file_type == "DOCX":
        return extract_text_from_docx(file_path)

    if file_type in ["JPG", "JPEG", "PNG"]:
        return extract_text_from_image(file_path)

    raise ValueError(f"Unsupported file type for parsing: {file_type}")


def extract_email(text: str):
    pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
    match = re.search(pattern, text)

    if match:
        return match.group(0)

    return None


def extract_phone(text: str):
    pattern = r"(\+?\d[\d\s\-()]{8,}\d)"
    match = re.search(pattern, text)

    if match:
        phone = match.group(0)
        phone = re.sub(r"\s+", " ", phone).strip()
        return phone

    return None


def extract_name(text: str):
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    if not lines:
        return "Unknown Candidate"

    # Usually resume name is in the first few lines
    for line in lines[:5]:
        lower_line = line.lower()

        if (
            "resume" in lower_line
            or "curriculum" in lower_line
            or "email" in lower_line
            or "phone" in lower_line
            or "mobile" in lower_line
        ):
            continue

        if len(line.split()) <= 5 and not any(char.isdigit() for char in line):
            return line

    return lines[0]


def extract_skills(text: str):
    mapped_skills = extract_mapped_skills(text)

    return [
        {
            "skill_name": skill["skill_name"],
            "skill_category": skill["skill_category"],
            "confidence_score": skill["confidence_score"],
        }
        for skill in mapped_skills
    ]


def extract_experience_years(text: str) -> float:
    normalized_text = normalize_text_for_matching(text)

    patterns = [
        r"(\d+)\+?\s*years?\s*of\s*experience",
        r"experience\s*[:\-]?\s*(\d+)\+?\s*years?",
        r"(\d+)\+?\s*yrs?\s*of\s*experience",
        r"(\d+)\+?\s*years?\s*experience",
        r"total\s*experience\s*[:\-]?\s*(\d+)\+?\s*years?",
    ]

    years = []

    for pattern in patterns:
        matches = re.findall(pattern, normalized_text)

        for match in matches:
            try:
                years.append(float(match))
            except ValueError:
                pass

    if years:
        return max(years)

    return 0.0


def extract_education(text: str):
    education_keywords = [
        "b.tech",
        "btech",
        "m.tech",
        "mtech",
        "b.sc",
        "bsc",
        "m.sc",
        "msc",
        "bca",
        "mca",
        "be",
        "b.e",
        "me",
        "m.e",
        "bachelor",
        "master",
        "degree",
        "computer science",
        "information technology",
        "engineering",
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]
    education_lines = []

    for line in lines:
        lower_line = line.lower()

        if any(keyword in lower_line for keyword in education_keywords):
            education_lines.append(line)

    return "\n".join(education_lines[:5]) if education_lines else None


def extract_projects(text: str):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    project_lines = []

    capture = False

    for line in lines:
        lower_line = line.lower()

        if "project" in lower_line or "projects" in lower_line:
            capture = True
            project_lines.append(line)
            continue

        if capture:
            if any(
                section in lower_line
                for section in [
                    "education",
                    "experience",
                    "skills",
                    "technical skills",
                    "certification",
                    "certifications",
                    "declaration",
                ]
            ):
                break

            project_lines.append(line)

            if len(project_lines) >= 10:
                break

    return "\n".join(project_lines) if project_lines else None


def extract_certifications(text: str):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    certification_lines = []

    capture = False

    for line in lines:
        lower_line = line.lower()

        if "certification" in lower_line or "certifications" in lower_line:
            capture = True
            certification_lines.append(line)
            continue

        if capture:
            if any(
                section in lower_line
                for section in [
                    "education",
                    "experience",
                    "skills",
                    "technical skills",
                    "projects",
                    "declaration",
                ]
            ):
                break

            certification_lines.append(line)

            if len(certification_lines) >= 6:
                break

    return "\n".join(certification_lines) if certification_lines else None


def build_candidate_profile(text: str):
    basic_profile = {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience_years": extract_experience_years(text),
        "projects": extract_projects(text),
        "certifications": extract_certifications(text),
    }

    semantic_profile = build_semantic_profile(
        raw_text=text,
        basic_profile=basic_profile,
    )

    profile = {
        "name": basic_profile["name"],
        "email": basic_profile["email"],
        "phone": basic_profile["phone"],
        "skills": basic_profile["skills"],
        "education": basic_profile["education"],
        "experience_years": basic_profile["experience_years"],
        "projects": basic_profile["projects"],
        "certifications": basic_profile["certifications"],
        "domain": semantic_profile["primary_domain"],
        "semantic_profile": semantic_profile,
    }

    return profile


def parse_resume_file(file_path: str, file_type: str):
    text = extract_resume_text(file_path, file_type)

    if not text or len(text.strip()) < 30:
        raise ValueError("Could not extract enough text from resume")

    profile = build_candidate_profile(text)

    return {
        "raw_text": text,
        "profile": profile,
        "profile_json": json.dumps(profile),
    }