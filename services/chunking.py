def chunk_text(text: str, chunk_size: int = 300, overlap: int = 50) -> list[str]:
    """
    Splits text into smaller chunks based on word count.
    """
    words = text.split()
    chunks = []
    i = 0
    if not words:
        return chunks
        
    while i < len(words):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
        i += chunk_size - overlap
        
    return chunks
