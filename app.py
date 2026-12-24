import os, time, json, sqlite3, hashlib
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from auth import init_db, register_user, verify_user, log_event, get_analytics
from rag import add_document, retrieve_context, extract_pdf_text, extract_image_caption
from llm import stream_answer
from guardrails import check_input, check_output

load_dotenv()
DATA = Path("data"); DATA.mkdir(exist_ok=True)
init_db()

st.set_page_config(page_title="CodeMentor AI", page_icon="🧠", layout="wide")
st.title("🧠 CodeMentor AI")
st.caption("A domain-specific coding assistant powered by RAG, conversational memory and multimodal inputs.")

if "user" not in st.session_state: st.session_state.user = None
if "messages" not in st.session_state: st.session_state.messages = []
if "memory" not in st.session_state: st.session_state.memory = []

with st.sidebar:
    st.header("Account")
    if st.session_state.user:
        st.success(f"Signed in as {st.session_state.user}")
        if st.button("Sign out"):
            st.session_state.user = None; st.session_state.messages = []; st.rerun()
    else:
        tab1, tab2 = st.tabs(["Sign in", "Create account"])
        with tab1:
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_pw")
            if st.button("Sign in", use_container_width=True):
                user = verify_user(email, password)
                if user:
                    st.session_state.user = user; st.rerun()
                else: st.error("Invalid email or password.")
        with tab2:
            new_email = st.text_input("Email", key="reg_email")
            new_pw = st.text_input("Password (8+ characters)", type="password", key="reg_pw")
            if st.button("Create account", use_container_width=True):
                ok, msg = register_user(new_email, new_pw)
                (st.success if ok else st.error)(msg)

    st.divider()
    st.subheader("Knowledge base")
    if st.session_state.user:
        uploads = st.file_uploader("Add PDF, TXT, MD or image", type=["pdf","txt","md","png","jpg","jpeg"], accept_multiple_files=True)
        if uploads and st.button("Index uploaded files"):
            for f in uploads:
                try:
                    if f.name.lower().endswith(".pdf"): content = extract_pdf_text(f)
                    elif f.type.startswith("image/"):
                        content = extract_image_caption(f.getvalue())
                    else: content = f.getvalue().decode("utf-8", errors="ignore")
                    count = add_document(st.session_state.user, f.name, content)
                    st.success(f"Indexed {f.name} ({count} chunks)")
                except Exception as e: st.error(f"{f.name}: {e}")
    st.caption("Your uploaded files are scoped to your account.")

if not st.session_state.user:
    st.info("Sign in or create an account to use the assistant.")
    st.stop()

pages = st.tabs(["Chat", "Usage analytics", "Project guide"])
with pages[0]:
    for m in st.session_state.messages:
        with st.chat_message(m["role"]): st.markdown(m["content"])
    prompt = st.chat_input("Ask a coding question, or upload a file in the sidebar…")
    if prompt:
        safe, reason = check_input(prompt)
        if not safe:
            st.warning(reason); log_event(st.session_state.user, "blocked_input"); st.stop()
        st.session_state.messages.append({"role":"user","content":prompt})
        with st.chat_message("user"): st.markdown(prompt)
        context = retrieve_context(st.session_state.user, prompt)
        history = st.session_state.messages[-8:]
        system_memory = "\n".join(st.session_state.memory[-6:])
        with st.chat_message("assistant"):
            placeholder = st.empty(); answer = ""
            try:
                for token in stream_answer(prompt, context, history, system_memory):
                    answer += token; placeholder.markdown(answer + "▌")
                placeholder.markdown(answer)
                ok, cleaned = check_output(answer)
                if not ok: answer = cleaned; placeholder.warning(cleaned)
            except Exception as e:
                answer = f"Unable to generate a response: {e}"
                placeholder.error(answer)
        st.session_state.messages.append({"role":"assistant","content":answer})
        st.session_state.memory.append(f"User asked: {prompt[:300]}. Assistant answered: {answer[:500]}")
        log_event(st.session_state.user, "chat")
with pages[1]:
    st.subheader("Usage analytics")
    stats = get_analytics(st.session_state.user)
    c1,c2,c3 = st.columns(3)
    c1.metric("Chat requests", stats["chat"]); c2.metric("Files indexed", stats["files"]); c3.metric("Blocked prompts", stats["blocked"])
    st.caption("Metrics are stored locally in SQLite. Add a hosted database and monitoring before production use.")
with pages[2]:
    st.subheader("How this project works")
    st.markdown("""
    1. **Authentication:** salted password hashes and per-user accounts.
    2. **RAG:** PDF/text/image ingestion → chunking → embeddings → Chroma retrieval.
    3. **Memory:** recent conversation turns are included in each request.
    4. **Multimodal:** PDF text extraction and image captioning through a vision-capable model.
    5. **Guardrails:** basic prompt screening and output safety checks.
    6. **Streaming:** tokens are rendered as they arrive.
    7. **Analytics:** per-user usage events stored in SQLite.

    **Important:** This is an educational MVP scaffold, not a certified production system. Do not upload secrets, private code, or regulated data.
    """)
