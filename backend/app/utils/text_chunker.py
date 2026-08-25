def chunk_text(text: str, size: int = 900, overlap: int = 150) -> list[str]:
    cleaned = " ".join(text.split())
    if not cleaned:
        return []
    chunks: list[str] = []
    i = 0
    while i < len(cleaned):
        chunk = cleaned[i : i + size]
        if chunk.strip():
            chunks.append(chunk.strip())
        i += max(size - overlap, 1)
    return chunks
