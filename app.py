import os, json, time
from flask import Flask, request, redirect, session, render_template
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "grana_insta_2026_forrados"
UPLOAD_FOLDER = "static/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def load_json(path, default):
    if not os.path.exists(path): return default
    try:
        with open(path, "r") as f: return json.load(f)
    except: return default

def save_json(path, data):
    with open(path, "w") as f: json.dump(data, f, indent=2)

@app.route("/")
def home():
    if "user" in session: return redirect("/feed")
    return render_template("home.html")

@app.route("/register", methods=["GET","POST"])
def register():
    users = load_json("usuarios.json", [])
    if request.method == "POST":
        u = request.form.get("username").strip()
        p = request.form.get("password").strip()
        if any(x["username"]==u for x in users):
            return "Usuario ya existe <a href='/register'>volver</a>"
        users.append({"username":u,"password":p})
        save_json("usuarios.json", users)
        session["user"]=u
        return redirect("/feed")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    users = load_json("usuarios.json", [])
    if request.method == "POST":
        u = request.form.get("username").strip()
        p = request.form.get("password").strip()
        if any(x["username"]==u and x["password"]==p for x in users):
            session["user"]=u
            return redirect("/feed")
        return "Mal <a href='/login'>reintentar</a>"
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/feed")
def feed():
    if "user" not in session: return redirect("/login")
    posts = load_json("posts.json", [])
    posts = sorted(posts, key=lambda x: x["id"], reverse=True)
    return render_template("feed.html", posts=posts, me=session["user"])

@app.route("/upload", methods=["GET","POST"])
def upload():
    if "user" not in session: return redirect("/login")
    if request.method == "POST":
        desc = request.form.get("desc","")
        file = request.files.get("foto")
        filename = ""
        if file and file.filename:
            filename = f"{int(time.time())}_{secure_filename(file.filename)}"
            file.save(os.path.join(UPLOAD_FOLDER, filename))
        posts = load_json("posts.json", [])
        posts.append({"id": int(time.time()*1000), "user": session["user"], "desc": desc, "img": filename, "likes": [], "comments": []})
        save_json("posts.json", posts)
        return redirect("/feed")
    return render_template("upload.html")

@app.route("/like/<int:post_id>")
def like(post_id):
    posts = load_json("posts.json", [])
    for p in posts:
        if p["id"]==post_id:
            if session["user"] in p["likes"]: p["likes"].remove(session["user"])
            else: p["likes"].append(session["user"])
    save_json("posts.json", posts)
    return redirect("/feed")

@app.route("/comment/<int:post_id>", methods=["POST"])
def comment(post_id):
    txt = request.form.get("text","").strip()
    if not txt: return redirect("/feed")
    posts = load_json("posts.json", [])
    for p in posts:
        if p["id"]==post_id:
            p["comments"].append({"user":session["user"],"text":txt})
    save_json("posts.json", posts)
    return redirect("/feed")

@app.route("/chat")
def chat_list():
    if "user" not in session: return redirect("/login")
    users = load_json("usuarios.json", [])
    others = [u["username"] for u in users if u["username"]!=session["user"]]
    return render_template("chat_list.html", users=others)

@app.route("/chat/<other>")
def chat(other):
    chats = load_json("chats.json", [])
    conv = [c for c in chats if (c["from"]==session["user"] and c["to"]==other) or (c["from"]==other and c["to"]==session["user"])]
    return render_template("chat.html", other=other, msgs=conv, me=session["user"])

@app.route("/send/<other>", methods=["POST"])
def send(other):
    txt = request.form.get("text","").strip()
    if txt:
        chats = load_json("chats.json", [])
        chats.append({"from":session["user"],"to":other,"text":txt,"time":int(time.time())})
        save_json("chats.json", chats)
    return redirect(f"/chat/{other}")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
