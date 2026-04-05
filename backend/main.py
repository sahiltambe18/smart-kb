import uuid
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

import google.generativeai as genai
import os
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from embeddings import get_embedding, get_embeddings_batch
from parser import extract_text_from_docx, chunk_text
from pinecone_db import upsert_chunks, search

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

app = FastAPI(title="Smart Issue Resolution KB")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a .docx file, chunk it, embed chunks, and store in Pinecone."""
    file_bytes = await file.read()
    filename = file.filename or "unknown"

    # Extract text from docx
    text = extract_text_from_docx(file_bytes)
    if not text.strip():
        return {"error": "No text content found in file"}

    # Chunk the text
    chunks = chunk_text(text, chunk_size=500, overlap=50)

    # Embed all chunks
    embeddings = get_embeddings_batch(chunks)

    # Prepare vectors for Pinecone
    doc_id = str(uuid.uuid4())[:8]
    now = datetime.now(timezone.utc).isoformat()
    vectors = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        vector_id = f"{doc_id}_chunk_{i}"
        metadata = {
            "text": chunk,
            "source_file": filename,
            "chunk_index": i,
            "total_chunks": len(chunks),
            "created_at": now,
        }
        vectors.append((vector_id, embedding, metadata))

    upsert_chunks(vectors)

    return {
        "status": "ok",
        "filename": filename,
        "chunks_stored": len(chunks),
        "doc_id": doc_id,
    }


@app.get("/search")
def search_issues(q: str):
    """Semantic search over stored chunks, then use Gemini to generate an answer."""
    # Embed the query
    query_vector = get_embedding(q)

    # Search Pinecone for relevant chunks
    results = search(query_vector, top_k=5)

    if not results:
        return {"query": q, "answer": "No relevant information found.", "sources": []}

    # Build context from retrieved chunks
    context_parts = []
    sources = []
    for r in results:
        chunk_text = r["metadata"].get("text", "")
        source_file = r["metadata"].get("source_file", "unknown")
        context_parts.append(chunk_text)
        sources.append({
            "file": source_file,
            "score": round(r["score"], 3),
            "preview": chunk_text[:150] + "..." if len(chunk_text) > 150 else chunk_text,
        })

    context = "\n\n---\n\n".join(context_parts)

    # Use Gemini to generate an answer
    model = genai.GenerativeModel("gemini-2.5-flash")
    prompt = f"""You are a helpful technical support assistant. Based on the following knowledge base excerpts, answer the user's question.
If the information is not sufficient, say so. Be concise and specific. If there are code snippets relevant to the answer, include them.

KNOWLEDGE BASE CONTEXT:
{context}

USER QUESTION: {q}

ANSWER:"""

    response = model.generate_content(prompt)
    answer = response.text.strip()

    return {
        "query": q,
        "answer": answer,
        "sources": sources,
    }
