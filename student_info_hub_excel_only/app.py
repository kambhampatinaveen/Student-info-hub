import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from excel_utils import init_excel, read_students, add_student, update_student, delete_student, get_student_by_id

app = Flask(__name__, static_folder='static', template_folder='templates')
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# Initialize Excel file on startup
init_excel()

# ----------- Demo Admin Credentials -----------
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

# --------------- Helpers ----------------------
def is_logged_in():
    return "user_role" in session

def is_admin():
    return session.get("user_role") == "admin"

def is_student():
    return session.get("user_role") == "student"

# --------------- Routes -----------------------
@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        role = request.form.get("role")
        username = request.form.get("username")
        password = request.form.get("password")

        if role == "admin":
            if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
                session["user_role"] = "admin"
                session["username"] = ADMIN_USERNAME
                flash("Welcome, Admin!", "success")
                return redirect(url_for("admin_dashboard"))
            else:
                flash("Invalid admin credentials", "danger")
                return redirect(url_for("login"))

        elif role == "student":
            # username field will be student ID for students
            student = get_student_by_id(username)
            if student and check_password_hash(student["password_hash"], password):
                session["user_role"] = "student"
                session["student_id"] = student["id"]
                session["username"] = student["name"]
                flash("Login successful!", "success")
                return redirect(url_for("student_dashboard"))
            else:
                flash("Invalid student ID or password", "danger")
                return redirect(url_for("login"))
        else:
            flash("Please choose a role", "warning")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out.", "info")
    return redirect(url_for("home"))

# --------------- Student Views ----------------
@app.route("/student/dashboard")
def student_dashboard():
    if not is_student():
        flash("Please log in as a student.", "warning")
        return redirect(url_for("login"))
    student = get_student_by_id(session.get("student_id"))
    return render_template("dashboard.html", student=student)

@app.route("/student/change_password", methods=["GET", "POST"])
def student_change_password():
    if not is_student():
        flash("Please log in as a student.", "warning")
        return redirect(url_for("login"))
    student_id = session.get("student_id")
    student = get_student_by_id(student_id)
    if request.method == "POST":
        current = request.form.get("current_password")
        new_pw = request.form.get("new_password")
        confirm = request.form.get("confirm_password")

        if not check_password_hash(student["password_hash"], current):
            flash("Current password incorrect.", "danger")
            return redirect(url_for("student_change_password"))
        if new_pw != confirm:
            flash("New passwords do not match.", "warning")
            return redirect(url_for("student_change_password"))
        update_student(student_id, password_hash=generate_password_hash(new_pw))
        flash("Password updated successfully.", "success")
        return redirect(url_for("student_dashboard"))
    return render_template("student_change_password.html", student=student)

# --------------- Admin Views ------------------
@app.route("/admin/dashboard")
def admin_dashboard():
    if not is_admin():
        flash("Please log in as admin.", "warning")
        return redirect(url_for("login"))
    q = request.args.get("q", "").strip().lower()
    students = read_students()
    if q:
        students = [s for s in students if q in s["id"].lower() or q in s["name"].lower() or q in s["email"].lower() or q in s["course"].lower()]
    return render_template("admin_dashboard.html", students=students, q=q)

@app.route("/admin/add", methods=["GET", "POST"])
def admin_add():
    if not is_admin():
        flash("Please log in as admin.", "warning")
        return redirect(url_for("login"))
    if request.method == "POST":
        student_id = request.form.get("id").strip()
        name = request.form.get("name").strip()
        email = request.form.get("email").strip()
        course = request.form.get("course").strip()
        password = request.form.get("password").strip()

        if not all([student_id, name, email, course, password]):
            flash("All fields are required.", "warning")
            return redirect(url_for("admin_add"))

        # prevent duplicate IDs
        if get_student_by_id(student_id):
            flash("Student ID already exists.", "danger")
            return redirect(url_for("admin_add"))

        add_student(student_id, name, email, course, generate_password_hash(password))
        flash("Student added.", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("admin_add.html")

@app.route("/admin/edit/<student_id>", methods=["GET", "POST"])
def admin_edit(student_id):
    if not is_admin():
        flash("Please log in as admin.", "warning")
        return redirect(url_for("login"))
    student = get_student_by_id(student_id)
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        name = request.form.get("name").strip()
        email = request.form.get("email").strip()
        course = request.form.get("course").strip()
        password = request.form.get("password").strip()

        password_hash = student["password_hash"]
        if password:
            password_hash = generate_password_hash(password)

        update_student(student_id, name=name, email=email, course=course, password_hash=password_hash)
        flash("Student updated.", "success")
        return redirect(url_for("admin_dashboard"))

    return render_template("edit_student.html", student=student)

@app.route("/admin/delete/<student_id>", methods=["POST"])
def admin_delete(student_id):
    if not is_admin():
        flash("Please log in as admin.", "warning")
        return redirect(url_for("login"))
    delete_student(student_id)
    flash("Student deleted.", "info")
    return redirect(url_for("admin_dashboard"))

@app.route("/admin/view/<student_id>")
def admin_view(student_id):
    if not is_admin():
        flash("Please log in as admin.", "warning")
        return redirect(url_for("login"))
    student = get_student_by_id(student_id)
    if not student:
        flash("Student not found.", "danger")
        return redirect(url_for("admin_dashboard"))
    return render_template("view_student.html", student=student)

if __name__ == "__main__":
    app.run(debug=True)