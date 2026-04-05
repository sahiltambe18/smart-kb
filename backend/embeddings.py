import os
import google.generativeai as genai

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

EMBED_MODEL = "models/gemini-embedding-001"


def get_embedding(text: str) -> list[float]:
    """Generate an embedding vector for the given text."""
    result = genai.embed_content(model=EMBED_MODEL, content=text)
    return result["embedding"]


def get_embeddings_batch(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for a batch of texts."""
    result = genai.embed_content(model=EMBED_MODEL, content=texts)
    return result["embedding"]
