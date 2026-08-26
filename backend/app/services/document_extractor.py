from pathlib import Path

from docx import Document
from pypdf import PdfReader
from pptx import Presentation

SUPPORTED_TYPES = {
    "pdf",
    "docx",
    "pptx",
    "txt",
}


def extract_pdf(path: str) -> str:
    reader = PdfReader(path)
    pages = []
    for page in reader.pages:
        text = page.extract_text()
        if text and text.strip():
            pages.append(text.strip())
    return "\n\n".join(pages)


def extract_docx(path: str) -> str:
    document = Document(path)
    paragraphs = []
    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            paragraphs.append(text)
    return "\n\n".join(paragraphs)


def extract_pptx(path: str) -> str:
    presentation = Presentation(path)
    slides = []
    for slide in presentation.slides:
        slide_text = []
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text = shape.text.strip()
                if text:
                    slide_text.append(text)
        if slide_text:
            slides.append("\n".join(slide_text))
    return "\n\n".join(slides)


def extract_txt(path: str) -> str:
    return Path(path).read_text(encoding="utf-8", errors="ignore")


def extract_text(path: str, file_type: str) -> str:
    file_type = (file_type or "").lower().lstrip(".")
    if file_type not in SUPPORTED_TYPES:
        raise ValueError(f"Unsupported file type: {file_type}")

    if file_type == "pdf":
        return extract_pdf(path)
    if file_type == "docx":
        return extract_docx(path)
    if file_type == "pptx":
        return extract_pptx(path)
    return extract_txt(path)
