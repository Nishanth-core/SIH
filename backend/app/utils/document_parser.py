from pathlib import Path


def extract_text(path: str, file_type: str) -> str:
    p = Path(path)
    ext = (file_type or p.suffix).lower().lstrip(".")
    if ext in {"txt", "md"}:
        return p.read_text(encoding="utf-8", errors="ignore")
    if ext == "pdf":
        from pypdf import PdfReader

        reader = PdfReader(str(p))
        return "\n\n".join((page.extract_text() or "") for page in reader.pages)
    if ext == "docx":
        import docx

        doc = docx.Document(str(p))
        return "\n".join(para.text for para in doc.paragraphs)
    if ext in {"pptx", "ppt"}:
        from pptx import Presentation

        prs = Presentation(str(p))
        parts: list[str] = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    parts.append(shape.text)
        return "\n".join(parts)
    return p.read_text(encoding="utf-8", errors="ignore")
