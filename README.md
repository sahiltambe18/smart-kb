# Smart Issue Resolution Knowledge Base

Upload technical docs (.docx from Google Docs), chunk and embed them, then search with natural language and get LLM-generated answers with formatted code blocks and rich text.

## Stack

- **Backend:** Python FastAPI
- **Vector DB:** Pinecone (3072-dimensional, cosine metric)
- **Embeddings:** Google Gemini `text-embedding-004`
- **LLM:** Google Gemini 2.5 Flash
- **Frontend:** HTML + Tailwind CSS + Marked.js + Highlight.js

## Features

- Upload `.docx` files exported from Google Docs
- Automatic text extraction, chunking (500 chars with 50-char overlap), and vector embedding
- Semantic search powered by Pinecone vector similarity
- LLM-generated answers with full markdown rendering:
  - Syntax-highlighted code blocks (JavaScript, HTML, and auto-detection)
  - Styled inline code, lists, headings, blockquotes, and links
- Source attribution with relevance scores

## Setup

### 1. Pinecone Index

Create a Pinecone index named `smart-kb` with **3072 dimensions**, **cosine** metric, **dense** vectors.

### 2. Backend

```bash
cd backend
cp .env.example .env
# Fill in GOOGLE_API_KEY and PINECONE_API_KEY

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

uvicorn main:app --reload
```

### 3. Frontend

Open `frontend/index.html` in a browser. The frontend connects to the backend at `http://localhost:8000`.

## Usage

1. Export your Google Doc as `.docx`
2. Upload it via the UI
3. Search by describing your issue — get a formatted LLM answer plus source chunks with relevance scores

## API

| Endpoint | Method | Description |
|---|---|---|
| `/upload` | POST | Upload a `.docx` file — extracts text, chunks it, embeds, and stores in Pinecone |
| `/search?q=<query>` | GET | Semantic search over stored chunks + Gemini-generated answer |

### Example Response

```json
{
  "query": "how to close cart drawer before checkout",
  "answer": "To close the cart drawer before checkout...",
  "sources": [
    {
      "file": "Cart-Drawer-Components.docx",
      "score": 0.81,
      "preview": "Closing Side Cart Before Checkout..."
    }
  ]
}
```

## Project Structure

```
smart-kb/
  backend/
    main.py           # FastAPI app — upload & search endpoints
    parser.py          # DOCX text extraction & chunking
    embeddings.py      # Google Gemini embedding calls
    pinecone_db.py     # Pinecone upsert & search
    requirements.txt
    .env.example
  frontend/
    index.html         # Single-file UI with markdown rendering
```
