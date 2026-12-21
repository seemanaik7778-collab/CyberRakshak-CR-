import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "cyberrakshak-demo-secret-key"
def init_db():
    conn = sqlite3.connect("cyberrakshak.db")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            message TEXT NOT NULL,
            submission_type TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

init_db()

@app.route("/checker")
def checker():
    return render_template("checker.html")
@app.route("/tips")
def tips():
    return render_template("tips.html")
@app.route("/about")
def about():
    return render_template("about.html")
@app.route("/report")
def report():
    return render_template("report.html")
@app.route("/faq")
def faq():
    return render_template("faq.html")
@app.route("/quiz")
def quiz():
    return render_template("quiz.html")
@app.route("/contact")
def contact():
    return render_template("contact.html")
@app.route("/")
def home():
    return render_template("index.html")
@app.route("/check", methods=["POST"])
def check():
    message = request.form.get("message", "")

    keywords = ["urgent", "prize", "winner", "verify",
                "otp", "password", "click", "bank"]

    found = [word for word in keywords if word in message.lower()]

    if found:
        result = "Warning: This message contains suspicious words."
    else:
        result = "No suspicious words found. Still be careful!"

    return f"<h2>{result}</h2><p>Words found: {', '.join(found) or 'None'}</p><a href='/checker'>Go Back</a>"

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = generate_password_hash("Cyber@123")

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if (username == ADMIN_USERNAME and
                check_password_hash(ADMIN_PASSWORD_HASH, password)):
            session["admin"] = True
            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password!")

    return render_template("admin_login.html")
@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin"):
        return redirect(url_for("admin_login"))

    conn = sqlite3.connect("cyberrakshak.db")
    conn.row_factory = sqlite3.Row
    submissions = conn.execute(
        "SELECT * FROM submissions ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template(
        "admin_dashboard.html",
        submissions=submissions
    )

@app.route("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_login"))
@app.route("/submit", methods=["GET", "POST"])
def submit():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        message = request.form.get("message", "").strip()
        submission_type = request.form.get("submission_type", "")

        if not name or not message or submission_type not in ["Report", "Feedback"]:
            flash("Please fill all fields correctly.")
            return redirect(url_for("submit"))

        conn = sqlite3.connect("cyberrakshak.db")
        conn.execute(
            "INSERT INTO submissions (name, message, submission_type) VALUES (?, ?, ?)",
            (name, message, submission_type)
        )
        conn.commit()
        conn.close()

        flash("Your submission has been saved!")
        return redirect(url_for("submit"))

    return render_template("submit.html")

if __name__ == "__main__":
    app.run(debug=True)