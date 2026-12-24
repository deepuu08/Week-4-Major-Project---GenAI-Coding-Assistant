# Architecture

```text
User
  |
  v
Streamlit UI ---- Authentication (PBKDF2 + SQLite)
  |
  +---- Upload PDF/TXT/MD/Image
  |        |
  |        +--> PDF text extraction / Vision image description
  |        +--> Chunking --> Embeddings --> Chroma vector store
  |
  +---- User question
           |
           +--> Input guardrail
           +--> Embed query --> user-filtered vector retrieval
           +--> Recent conversation memory
           +--> Prompt assembly --> LLM streaming
           +--> Output guardrail --> UI
           +--> Usage event --> SQLite analytics
```

## Data isolation
Each Chroma record stores the account email as metadata and retrieval applies a metadata filter. This is a demo-level control; a production deployment should use immutable user IDs, authorization tests, and a vector store with stronger tenant isolation.

## Model calls
- Chat: `CHAT_MODEL`
- Vision: `VISION_MODEL`
- Embeddings: `EMBEDDING_MODEL`

## Main limitations
Memory currently lives in Streamlit session state and is not durable across sign-outs/sessions. PDF processing extracts selectable text; scanned PDFs need OCR. The image path expects common JPEG/PNG content and currently sends the bytes as JPEG, so convert other image formats to JPEG before upload if the vision endpoint rejects them.
