from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from flask import session


app = Flask(__name__)
app.secret_key = "examsecret"


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password),
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["username"] = username
            return redirect(url_for("dashboard"))
        else:
            return "Invalid username or password"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM exams")
    exams = cursor.fetchall()

    cursor.execute("""
    SELECT 
        results.id,
        exams.title,
        results.score,
        COUNT(questions.id)
    FROM results
    JOIN exams ON results.exam_id = exams.id
    JOIN questions ON exams.id = questions.exam_id
    GROUP BY results.id
    ORDER BY results.id DESC
    LIMIT 5
    """)
    results = cursor.fetchall()

    conn.close()

    return render_template(
    "dashboard.html",
    exams=exams,
    results=results,
    username=session.get("username"),
)





@app.route("/exam/<int:exam_id>", methods=["GET", "POST"])
def exam(exam_id):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM questions WHERE exam_id=?", (exam_id,))
    questions = cursor.fetchall()

    if "current_q" not in session:
        session["current_q"] = 0
        session["score"] = 0
        session["attempted"] = 0

    if request.method == "POST":
        action = request.form.get("action")

        if action == "next":
            q = questions[session["current_q"]]
            selected = request.form.get("answer")

            if selected:
                session["attempted"] += 1
                if selected == q[7]:
                    session["score"] += 1

            session["current_q"] += 1

        elif action == "skip":
            session["current_q"] += 1

        elif action == "end":
            score = session["score"]
            attempted = session["attempted"]
            total = len(questions)

            cursor.execute(
                "INSERT INTO results (username, exam_id, score) VALUES (?, ?, ?)",
                ("student1", exam_id, score),
            )
            conn.commit()

            session.clear()
            conn.close()

            return render_template(
                "result.html",
                score=score,
                attempted=attempted,
                total=total,
            )

    if session["current_q"] >= len(questions):
        score = session["score"]
        attempted = session["attempted"]
        total = len(questions)

        cursor.execute(
            "INSERT INTO results (username, exam_id, score) VALUES (?, ?, ?)",
            ("student1", exam_id, score),
        )
        conn.commit()

        session.clear()
        conn.close()

        return render_template(
            "result.html",
            score=score,
            attempted=attempted,
            total=total,
        )

    current_question = questions[session["current_q"]]
    conn.close()

    return render_template("exam.html", question=current_question)

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)
