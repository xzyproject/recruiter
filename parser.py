from __future__ import annotations

from io import BytesIO

from docx import Document
from pypdf import PdfReader

from schemas import ParsedResumeDict
from utils import (
    extract_education,
    extract_email,
    extract_name,
    extract_phone,
    extract_skills,
    extract_years_of_experience,
    looks_like_image_resume,
    normalize_multiline_text,
    summarize_experience,
)


def extract_text_from_file(file_name: str, file_bytes: bytes) -> str:
    suffix = file_name.lower().rsplit(".", 1)[-1]
    if suffix == "pdf":
        reader = PdfReader(BytesIO(file_bytes))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == "docx":
        document = Document(BytesIO(file_bytes))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    raise ValueError(f"Unsupported file type: {file_name}")


def parse_resume(file_name: str, file_bytes: bytes) -> ParsedResumeDict:
    try:
        raw_text = normalize_multiline_text(extract_text_from_file(file_name, file_bytes).strip())
        if not raw_text:
            raise ValueError("No text extracted from file")
        if looks_like_image_resume(raw_text):
            raise ValueError("Image-based resume detected; OCR text unavailable")
        return {
            "file_name": file_name,
            "raw_text": raw_text,
            "name": extract_name(raw_text, file_name),
            "email": extract_email(raw_text),
            "phone": extract_phone(raw_text),
            "skills": extract_skills(raw_text),
            "years_of_experience": extract_years_of_experience(raw_text),
            "education": extract_education(raw_text),
            "experience_summary": summarize_experience(raw_text),
            "parsed_successfully": True,
            "parsing_error": "",
        }
    except Exception as exc:  # noqa: BLE001
        return {
            "file_name": file_name,
            "raw_text": "",
            "name": file_name.rsplit(".", 1)[0],
            "email": "",
            "phone": "",
            "skills": [],
            "years_of_experience": 0.0,
            "education": "",
            "experience_summary": "",
            "parsed_successfully": False,
            "parsing_error": str(exc),
        }
