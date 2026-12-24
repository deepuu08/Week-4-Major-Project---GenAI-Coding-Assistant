import sqlite3, hashlib, os, re
DB = os.getenv("DB_PATH", "data/app.db")
def conn():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB, check_same_thread=False)
def init_db():
    with conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS users(email TEXT PRIMARY KEY, salt TEXT, pw_hash TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, email TEXT, event TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
        c.execute("CREATE TABLE IF NOT EXISTS docs(id INTEGER PRIMARY KEY, email TEXT, filename TEXT, chunk TEXT)")
def _hash(pw, salt): return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), 200000).hex()
def register_user(email, password):
    email=email.strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email): return False, "Enter a valid email."
    if len(password)<8: return False, "Password must contain at least 8 characters."
    salt=os.urandom(16).hex()
    try:
        with conn() as c: c.execute("INSERT INTO users VALUES(?,?,?)",(email,salt,_hash(password,salt)))
        return True, "Account created. Sign in now."
    except sqlite3.IntegrityError: return False, "That email already has an account."
def verify_user(email,password):
    with conn() as c: row=c.execute("SELECT salt,pw_hash FROM users WHERE email=?",(email.strip().lower(),)).fetchone()
    return email.strip().lower() if row and _hash(password,row[0])==row[1] else None
def log_event(email,event):
    with conn() as c: c.execute("INSERT INTO events(email,event) VALUES(?,?)",(email,event))
def get_analytics(email):
    with conn() as c:
        chat=c.execute("SELECT COUNT(*) FROM events WHERE email=? AND event='chat'",(email,)).fetchone()[0]
        blocked=c.execute("SELECT COUNT(*) FROM events WHERE email=? AND event='blocked_input'",(email,)).fetchone()[0]
        docs=c.execute("SELECT COUNT(DISTINCT filename) FROM docs WHERE email=?",(email,)).fetchone()[0]
    return {"chat":chat,"blocked":blocked,"files":docs}
