import os, re, sqlite3
from pathlib import Path
from pypdf import PdfReader
from openai import OpenAI
from auth import conn, log_event
def chunks(text, size=850, overlap=120):
    text=re.sub(r"\s+"," ",text).strip()
    return [text[i:i+size] for i in range(0,len(text),size-overlap) if text[i:i+size].strip()]
def embed(texts):
    client=OpenAI()
    result=client.embeddings.create(model=os.getenv("EMBEDDING_MODEL","text-embedding-3-small"),input=texts)
    return [x.embedding for x in result.data]
def add_document(email, filename, text):
    pieces=chunks(text)
    if not pieces: raise ValueError("No readable text found.")
    vectors=embed(pieces)
    with conn() as c:
        c.execute("DELETE FROM docs WHERE email=? AND filename=?",(email,filename))
        c.executemany("INSERT INTO docs(email,filename,chunk) VALUES(?,?,?)",[(email,filename,p) for p in pieces])
    # Chroma is used as the vector index; user id is part of each record's metadata.
    import chromadb
    client=chromadb.PersistentClient(path="data/chroma")
    col=client.get_or_create_collection("knowledge")
    ids=[f"{email}:{filename}:{i}" for i in range(len(pieces))]
    col.upsert(ids=ids,documents=pieces,embeddings=vectors,metadatas=[{"email":email,"filename":filename} for _ in pieces])
    log_event(email,"file_indexed")
    return len(pieces)
def retrieve_context(email, query, k=4):
    import chromadb
    client=chromadb.PersistentClient(path="data/chroma")
    try: col=client.get_collection("knowledge")
    except Exception: return ""
    result=col.query(query_embeddings=embed([query]),n_results=k,where={"email":email})
    docs=(result.get("documents") or [[]])[0]
    return "\n\n".join(docs)
def extract_pdf_text(upload):
    reader=PdfReader(upload)
    return "\n".join(p.extract_text() or "" for p in reader.pages)
def extract_image_caption(data):
    import base64
    client=OpenAI()
    b64=base64.b64encode(data).decode()
    response=client.chat.completions.create(model=os.getenv("VISION_MODEL","gpt-4o-mini"),messages=[{"role":"user","content":[{"type":"text","text":"Describe this image for a coding knowledge base. Extract visible code and explain what is shown."},{"type":"image_url","image_url":{"url":f"data:image/jpeg;base64,{b64}"}}]}],max_tokens=700)
    return response.choices[0].message.content
