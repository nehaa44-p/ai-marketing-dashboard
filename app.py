from flask import Flask, render_template, request, redirect, session
import mysql.connector
import os
import pandas as pd

app = Flask(__name__)
app.secret_key = "secret123"

# -------- UPLOAD FOLDER --------
UPLOAD_FOLDER = "uploads"

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


# -------- DB CONNECTION --------
def connect_db():
    return mysql.connector.connect(
        host=os.getenv("MYSQLHOST"),
        user=os.getenv("MYSQLUSER"),
        password=os.getenv("MYSQLPASSWORD"),
        database=os.getenv("MYSQLDATABASE"),
        port=int(os.getenv("MYSQLPORT"))
    )

# -------- LOGIN --------
@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    msg = request.args.get("msg")

    if request.method == "POST":
      try:
        email = request.form["email"]
        password = request.form["password"]

        conn = connect_db()
        cursor = conn.cursor()
        cursor.execute("SELECT name, password FROM users WHERE email=%s", (email,))
        user = cursor.fetchone()
        conn.close()

        if user and user[1] == password:
            session["user"] = email
            session["name"] = user[0]
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid credentials", msg=msg)
        
      except Exception as e:
          return str(e)

    return render_template("login.html", msg=msg)


# -------- REGISTER --------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # ✅ PASSWORD MATCH CHECK
        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match")

        # ✅ PASSWORD LENGTH CHECK
        if len(password) < 6:
            return render_template("register.html", error="Password must be at least 6 characters")

        conn = connect_db()
        cursor = conn.cursor()

        # ✅ CHECK DUPLICATE EMAIL
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            return render_template("register.html", error="Email already registered")

        # ✅ INSERT USER
        cursor.execute(
            "INSERT INTO users (name,email,phone,password) VALUES (%s,%s,%s,%s)",
            (name, email, phone, password)
        )
        conn.commit()
        conn.close()

        # ✅ REDIRECT WITH SUCCESS MESSAGE
        return redirect("/login?msg=registered")

    return render_template("register.html")


# -------- DASHBOARD --------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    return render_template(
        "dashboard.html",
        name=session["name"],
        data=False,
        labels=[],
        values=[],
        profile_image="profile.png"
    )


# -------- UPLOAD --------
@app.route("/upload", methods=["POST"])
def upload():
    if "user" not in session:
        return redirect("/login")

    # ✅ CHECK FILE
    if "file" not in request.files:
        return "No file uploaded"

    file = request.files["file"]

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], session["user"] + ".xlsx")
    file.save(filepath)

    df = pd.read_excel(filepath)

    # -------- CALCULATIONS --------
    total_campaigns = len(df)
    total_spend = df["Spend"].sum()
    total_conversions = df["Conversions"].sum()

    roi = round(total_conversions / total_spend, 2) if total_spend else 0
    conversion_rate = round(total_conversions / total_campaigns, 2) if total_campaigns else 0

    # -------- GROUP DATA --------
    platform_data = df.groupby("Platform")["Conversions"].sum()

    # -------- CHART DATA --------
    labels = [str(x) for x in platform_data.index]
    values = [int(x) for x in platform_data.values]

    # -------- BEST PLATFORM --------
    best_platform = platform_data.idxmax()
    best_value = int(platform_data.max())

    # -------- SUGGESTIONS --------
    suggestions = []
    for platform, value in platform_data.items():
        if value < best_value * 0.5:
            suggestions.append(f"Improve performance on {platform}")
        else:
            suggestions.append(f"{platform} is performing well")

    return render_template(
        "dashboard.html",
        name=session["name"],
        campaigns=total_campaigns,
        spend=total_spend,
        roi=roi,
        conversion=conversion_rate,
        labels=labels,
        values=values,
        best_platform=best_platform,
        suggestions=suggestions,
        data=True,
        profile_image="profile.png"
    )


# -------- LOGOUT --------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# -------- RUN --------
if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)