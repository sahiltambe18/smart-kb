from docx import Document


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract all text from a .docx file."""
    import io
    doc = Document(io.BytesIO(file_bytes))
    lines = []
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            lines.append(text)
    return "\n".join(lines)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """Split text into overlapping chunks by character count, respecting line boundaries."""
    lines = text.split("\n")
    chunks = []
    current_chunk = ""

    for line in lines:
        if len(current_chunk) + len(line) + 1 > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            # Keep overlap from end of current chunk
            current_chunk = current_chunk[-overlap:] + "\n" + line
        else:
            current_chunk = current_chunk + "\n" + line if current_chunk else line

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks
