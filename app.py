from flask import Flask, request, redirect, session, render_template_string, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import sqlite3, os, uuid

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-me-before-deploy")
DB = os.environ.get("DATABASE_PATH", "shadowchat.db")
UPLOAD_DIR = os.environ.get("UPLOAD_DIR", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
ALLOWED = {"png","jpg","jpeg","gif","webp","mp4","mov","pdf","txt","doc","docx","zip"}

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with connect() as c:
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE, nickname TEXT, password_hash TEXT)")
    c.execute("""CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY, sender TEXT, recipient TEXT, body TEXT, filename TEXT, reply_to INTEGER, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)""")

PAGE = """
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ShadowChat</title><style>
body{margin:0;background:#10131b;color:#e9eef8;font-family:Arial}main{max-width:720px;margin:auto;padding:16px}
section{background:#1b2230;border:1px solid #344054;border-radius:14px;padding:15px;margin:12px 0}
input,textarea,button{box-sizing:border-box;width:100%;padding:12px;margin:6px 0;border-radius:9px;border:1px solid #526078;background:#111722;color:white}
button{background:#6b67f5;border:0;font-weight:bold}.msg{padding:10px;margin:8px 0;border-radius:10px;background:#242e40;overflow-wrap:anywhere}
a{color:#aab7ff}.small{color:#9ba8bc;font-size:13px}
</style></head><body><main><h1>◈ ShadowChat</h1>
{% if user %}<p>Signed in: <b>{{user}}</b> · <a href="/logout">Log out</a></p>
<section><form action="/send" method="post" enctype="multipart/form-data">
<input name="to" required placeholder="Recipient username">
<textarea name="body" placeholder="Write a message..."></textarea>
<label>Photo, video or file</label><input type="file" name="file">
<input name="reply_to" type="number" placeholder="Reply to message ID (optional)">
<button>Send</button></form></section>
<section><h2>Messages</h2>{% for m in messages %}
<div class="msg"><b>#{{m['id']}} · {{m['sender']}} → {{m['recipient']}}</b><p>{{m['body']}}</p>
{% if m['filename'] %}<a href="/uploads/{{m['filename']}}" target="_blank">Open attachment</a>{% endif %}
{% if m['reply_to'] %}<p class="small">Reply to #{{m['reply_to']}}</p>{% endif %}<small>{{m['created_at']}}</small></div>{% endfor %}</section>
{% else %}<section><h2>Sign up / Log in</h2><form method="post">
<input name="username" required placeholder="Username"><input name="nickname" placeholder="Nickname (signup)">
<input name="password" type="password" required placeholder="Password (8+ characters)">
<button name="action" value="signup">Sign up</button><button name="action" value="login">Log in</button></form></section>{% endif %}
<p class="small">Starter app only: not end-to-end encrypted. Do not upload sensitive files. Public launch needs security review, persistent storage and moderation.</p></main></body></html>
"""

@app.route("/", methods=["GET","POST"])
def home():
    if request.method == "POST":
        u = request.form.get("username","").strip().lower()
        p = request.form.get("password","")
        action = request.form.get("action")
        with connect() as c:
            row = c.execute("SELECT * FROM users WHERE username=?", (u,)).fetchone()
            if action == "signup":
                nick = request.form.get("nickname","").strip() or u
                if len(u) < 3 or len(p) < 8:
                    return "Username must be 3+ characters and password 8+ characters. <a href='/'>Back</a>"
                if row:
                    return "Username already exists. <a href='/'>Back</a>"
                c.execute("INSERT INTO users(username,nickname,password_hash) VALUES(?,?,?)", (u,nick,generate_password_hash(p)))
                session["user"] = u
                return redirect("/")
            if row and check_password_hash(row["password_hash"], p):
                session["user"] = u
                return redirect("/")
        return "Login failed. <a href='/'>Back</a>"
    messages = []
    if session.get("user"):
        with connect() as c:
            messages = c.execute("SELECT * FROM messages WHERE sender=? OR recipient=? ORDER BY id DESC LIMIT 100", (session["user"],session["user"])).fetchall()
    return render_template_string(PAGE, user=session.get("user"), messages=messages)

@app.route("/send", methods=["POST"])
def send():
    if not session.get("user"): return redirect("/")
    to = request.form.get("to","").strip().lower()
    body = request.form.get("body","").strip()
    reply = request.form.get("reply_to") or None
    f = request.files.get("file")
    saved = None
    if f and f.filename:
        safe = secure_filename(f.filename)
        ext = safe.rsplit(".",1)[-1].lower() if "." in safe else ""
        if ext not in ALLOWED: return "File type not allowed. <a href='/'>Back</a>"
        saved = uuid.uuid4().hex + "_" + safe
        f.save(os.path.join(UPLOAD_DIR,saved))
    with connect() as c:
        if not c.execute("SELECT 1 FROM users WHERE username=?", (to,)).fetchone():
            return "Recipient not found. <a href='/'>Back</a>"
        if not body and not saved: return "Add a message or attachment. <a href='/'>Back</a>"
        c.execute("INSERT INTO messages(sender,recipient,body,filename,reply_to) VALUES(?,?,?,?,?)", (session["user"],to,body,saved,reply))
    return redirect("/")

@app.route("/uploads/<name>")
def uploads(name):
    return send_from_directory(UPLOAD_DIR, name)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT",5000)))
