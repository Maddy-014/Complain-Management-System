from flask import Flask, render_template, request, redirect, session
import psycopg2

app = Flask(__name__)
app.secret_key = "secret_key_here"   # you can change this

# Database connection
def get_connection():
    return psycopg2.connect(
        database="complaintSystem",
        user="postgres",
        password="Maddy0014#",   # <-- put your postgres password here
        host="localhost",
        port="5432"
    )

@app.route("/")
def index():
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password) VALUES (%s, %s, %s)",
                    (name, email, password))
        conn.commit()
        cur.close()
        conn.close()

        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, name, password FROM users WHERE email = %s", (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user is None:
            return redirect("/login?error=user")

        if password != user[2]:
            return redirect("/login?error=password")

        session["user_id"] = user[0]
        session["user_name"] = user[1]   # ✅ Important line

        return redirect("/home")

    return render_template("login.html")

@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("home.html", name=session["user_name"])

@app.route("/complaint", methods=["GET", "POST"])
def complaint():
    # Ensure user is logged in
    if "user_id" not in session:
        return redirect("/login")

    if request.method == "POST":
        text = request.form["complaint"]

        conn = get_connection()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO complaints (user_id, complaint) VALUES (%s, %s)",
            (session["user_id"], text),
        )
        conn.commit()
        cur.close()
        conn.close()

        # ✅ Redirect back with success flag (only after submission)
        return redirect("/complaint?success=1")

    # Render the complaint form
    return render_template("complaint.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/my_complaints")
def my_complaints():
    if "user_id" not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT complaint, submitted_on
        FROM complaints
        WHERE user_id = %s
        ORDER BY submitted_on DESC
        """,
        (session["user_id"],),
    )
    data = cur.fetchall()
    cur.close()
    conn.close()

    # ✅ Render template (no redirect)
    return render_template("my_complaints.html", complaints=data)

if __name__ == "__main__":
    app.run(debug=True)
