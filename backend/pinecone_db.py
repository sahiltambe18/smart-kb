import os
from typing import Optional
from pinecone import Pinecone

_pc: Optional[Pinecone] = None
_index = None


def _get_index():
    global _pc, _index
    if _index is None:
        _pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index_name = os.getenv("PINECONE_INDEX_NAME", "smart-kb")
        _index = _pc.Index(index_name)
    return _index


def upsert_chunks(vectors: list):
    """Upsert a batch of (id, vector, metadata) tuples into Pinecone."""
    index = _get_index()
    # Pinecone accepts batches of up to 100
    for i in range(0, len(vectors), 100):
        batch = vectors[i:i + 100]
        index.upsert(vectors=batch)


def search(query_vector: list[float], top_k: int = 5) -> list[dict]:
    """Search Pinecone for the most similar chunks."""
    index = _get_index()
    results = index.query(vector=query_vector, top_k=top_k, include_metadata=True)
    return [
        {"id": m.id, "score": m.score, "metadata": m.metadata}
        for m in results.matches
    ]
