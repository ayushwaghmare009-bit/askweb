"""AskWeb: a professional research chatbot. Open http://127.0.0.1:5002"""
import json
import os
import secrets

from dotenv import load_dotenv
from flask import (Flask, Response, jsonify, redirect, render_template, request,
                   session, stream_with_context, url_for)

import db
import guard
import llm
import search
import verify

load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(24)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
db.init()


def line(kind, data):
    return json.dumps({"type": kind, "data": data}) + "\n"


def clean_history(raw):
    out = []
    for m in raw if isinstance(raw, list) else []:
        if isinstance(m, dict) and m.get("role") in ("user", "assistant") and isinstance(m.get("content"), str):
            out.append({"role": m["role"], "content": m["content"][:3000]})
    return out[-6:]


@app.get("/")
def home():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("index.html", name=session["user"])


@app.route("/register", methods=["GET", "POST"])
def register():
    error = ""
    if request.method == "POST":
        name = request.form.get("name", "").strip()[:40]
        email = request.form.get("email", "").strip()[:120]
        password = request.form.get("password", "")
        if not name or "@" not in email:
            error = "Please enter your name and a valid email."
        elif len(password) < 8:
            error = "Password must be at least 8 characters."
        elif not db.create_user(name, email, password):
            error = "That email is already registered. Please log in."
        else:
            return redirect(url_for("login"))
    return render_template("auth.html", mode="register", error=error)


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        user = db.check_login(request.form.get("email", "").strip(), request.form.get("password", ""))
        if user:
            session.clear()
            session["user"] = user["name"]
            return redirect(url_for("home"))
        error = "Wrong email or password."
    return render_template("auth.html", mode="login", error=error)


@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.post("/ask")
def ask():
    if "user" not in session:
        return jsonify(error="Please log in."), 401
    data = request.get_json(silent=True) or {}
    question = str(data.get("question", "")).strip()[:500]
    history = clean_history(data.get("history"))
    if not question:
        return Response(line("error", "Please type a question."), mimetype="application/x-ndjson")

    def generate():
        try:
            kind = guard.classify(question)
            if kind != "professional":
                yield line("token", guard.REPLIES[kind])
                return
            sources = []
            try:
                sources = search.search(llm.rewrite_query(history, question))
            except Exception:
                app.logger.exception("search failed")
            if sources:
                yield line("sources", [{"title": s["title"], "url": s["url"], "snippet": s["snippet"]} for s in sources])
                pieces = llm.answer_stream(question, history, sources)
            else:
                pieces = llm.answer_without_sources(question, history)
            answer = ""
            for piece in pieces:
                answer += piece
                yield line("token", piece)
            if sources:
                try:
                    result = verify.check(answer, sources)
                    if result:
                        yield line("confidence", result)
                except Exception:
                    app.logger.exception("verify failed")
        except Exception as err:
            app.logger.exception("ask failed")
            yield line("error", str(err)[:300])

    return Response(stream_with_context(generate()), mimetype="application/x-ndjson")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False, threaded=True)