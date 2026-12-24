# Week 4 — CodeMentor AI (NEXIS GenAI Platform)

A coding-domain GenAI assistant demonstrating RAG, conversation memory, PDF/image ingestion, guardrails, streaming, authentication and usage analytics.

## What is included
- Streamlit UI with account registration and sign-in (PBKDF2 password hashing).
- RAG: PDF/TXT/Markdown/image ingestion, chunking, OpenAI embeddings, persistent Chroma vector search.
- Per-user retrieval filtering.
- Recent-turn conversational memory.
- Image understanding through a vision-capable model; PDF text extraction.
- Streaming chat responses.
- Basic input/output guardrail hooks.
- SQLite usage analytics.
- Railway-ready `Procfile` and `Dockerfile`.

## Requirements
- Python 3.11 or 3.12 recommended.
- OpenAI API key with API billing/credits enabled.
- Internet connection for model API calls and package installation.

## Windows + VS Code setup
Open PowerShell in the project folder:

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
code .
```

Open `.env` in VS Code and replace `OPENAI_API_KEY=...` with your own key. Never share the key or commit `.env`.

Run:

```powershell
streamlit run app.py
```

Browser opens at `http://localhost:8501`.

## Demo checklist
1. Create an account and sign in.
2. Ask: `Explain the difference between an array and an ArrayList in Java.`
3. Upload a PDF or TXT containing course notes and click **Index uploaded files**.
4. Ask a question that can be answered from the uploaded notes.
5. Upload a screenshot of code to test image understanding.
6. Open Usage analytics and show request/file counts.

## Use NEXIS LLMs codebase as your foundation
This is a self-contained Week 4 application scaffold. Keep your existing NEXIS `LLMs` repository as the learning foundation: reuse the chapter concepts/notebooks for tokenization, embeddings, model prompting and inference. Do not copy the entire training repository into this deployable app. Add your selected notebook or chapter reference in your final presentation and explain which concept informed each pipeline stage.

## Deployment — Railway
1. Push this folder to a new GitHub repository.
2. Create a Railway project and deploy from that repository.
3. Add `OPENAI_API_KEY`, `CHAT_MODEL`, `VISION_MODEL`, `EMBEDDING_MODEL`, and `DB_PATH=data/app.db` as Railway variables.
4. Add a persistent volume mounted at `/app/data` so SQLite and Chroma data survive redeploys.
5. Set the start command to `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.
6. Open the generated public URL and test sign-in, RAG, and streaming.

For Docker, build with `docker build -t codementor-ai .` and run with `docker run --env-file .env -p 8501:8501 -v ${PWD}/data:/app/data codementor-ai`.

## Important production hardening
This is a portfolio/demo MVP, not a security-certified production service. Before real users or sensitive data:
- Replace the simple Streamlit session auth with managed OAuth/identity (Auth0, Clerk, Cognito) and secure session handling.
- Use managed Postgres and a tenant-aware vector database; enforce authorization in the data layer.
- Add rate limits, quotas, abuse monitoring, CSRF/session protections, secret management and audit logs.
- Use a robust policy classifier, prompt-injection defenses, output validation and human escalation.
- Add automated tests, observability, backups, retention/deletion controls and privacy disclosures.
- Do not use this for medical/legal decisions or upload confidential data.

## Troubleshooting
- `py -3.12` not found: install Python 3.12 and enable the Python Launcher.
- PowerShell blocks activation: run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` then activate again.
- API key error: check `.env` is in the same folder as `app.py`, and restart Streamlit.
- Chroma/SQLite data: stored under `data/`; deleting this folder removes local accounts and indexed data.
