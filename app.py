import os
import sqlite3

from flask import (
    Flask,
    render_template,
    request,
    jsonify,
    session,
    send_file,
    redirect,
    flash,
    url_for,
)

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

from ai.inference_engine import evaluate_loan
from ai.rules import RULES
from database import (
    create_tables,
    connect_db,
    save_application,
    parse_application_row,
)
from utils.auth import (
    hash_password,
    verify_password,
    needs_rehash,
    login_required,
)
from utils.validators import validate_signup, validate_application_form

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(32)

create_tables()


@app.context_processor
def inject_globals():
    return {
        "current_user": session.get("user_name"),
        "user_role": session.get("role"),
    }


def rules_for_display():
    return [
        {
            "id": rule["id"],
            "description": rule["description"],
            "cf": rule["cf"],
            "cf_label": "Positive" if rule["cf"] >= 0 else "Negative",
            "category": rule.get("category", "General"),
            "priority": rule.get("priority", 2),
        }
        for rule in RULES
    ]


def get_application_by_id(app_id, user_name=None):
    conn = connect_db()
    cursor = conn.cursor()
    if user_name:
        cursor.execute(
            "SELECT * FROM applications WHERE id=? AND user_name=?",
            (app_id, user_name),
        )
    else:
        cursor.execute("SELECT * FROM applications WHERE id=?", (app_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        return None
    return parse_application_row(row)


def build_application_pdf(app, file_path):
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    styles = getSampleStyleSheet()
    content = [
        Paragraph("NexaBank AI — Loan Application Report", styles["Title"]),
        Spacer(1, 16),
        Paragraph(f"<b>Applicant:</b> {app['user_name']}", styles["BodyText"]),
        Paragraph(f"<b>Application ID:</b> {app['id']}", styles["BodyText"]),
        Paragraph(f"<b>Date:</b> {app.get('created_at', 'N/A')}", styles["BodyText"]),
        Spacer(1, 12),
        Paragraph(
            f"""
            <b>Decision:</b> {app['decision']}<br/>
            <b>Certainty Factor:</b> {app['certainty_factor']}<br/>
            <b>Confidence:</b> {app.get('confidence', 'N/A')}%<br/>
            <b>Risk Level:</b> {app.get('risk_level', 'N/A')}<br/>
            <b>Credit Score:</b> {app['credit_score']}<br/>
            <b>Income:</b> Rs. {app['income']}<br/>
            <b>Loan Amount:</b> Rs. {app['loan_amount']}<br/>
            <b>Loan Term:</b> {app.get('loan_term', 60)} months<br/>
            <b>EMI:</b> Rs. {app.get('emi', 'N/A')}<br/>
            <b>Interest Rate:</b> {app.get('interest_rate', 'N/A')}%<br/>
            <b>Employment:</b> {app.get('employment_type', 'N/A')}<br/>
            <b>Purpose:</b> {app.get('loan_purpose', 'N/A')}<br/>
            """,
            styles["BodyText"],
        ),
        Spacer(1, 12),
        Paragraph(f"<b>Summary:</b> {app.get('summary', '')}", styles["BodyText"]),
    ]
    doc.build(content)


# ---------- Public auth pages ----------

@app.route("/")
def login_page():
    if session.get("user_name"):
        if session.get("role") == "admin":
            return redirect("/admin-dashboard")
        return redirect("/dashboard")
    return render_template("login.html")


@app.route("/signup-page")
def signup_page():
    return render_template("signup.html")


@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    errors = validate_signup(
        data.get("name", ""),
        data.get("email", ""),
        data.get("password", ""),
    )
    if errors:
        return jsonify({"message": errors[0], "success": False})

    name = data["name"].strip()
    email = data["email"].strip().lower()
    password = hash_password(data["password"])
    role = "admin" if email == "admin@gmail.com" else "user"

    conn = connect_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO users(name, email, password, role) VALUES (?, ?, ?, ?)",
            (name, email, password, role),
        )
        conn.commit()
        return jsonify({"message": "Account created successfully", "success": True})
    except sqlite3.IntegrityError:
        return jsonify({"message": "Email already exists", "success": False})
    finally:
        conn.close()


@app.route("/login", methods=["POST"])
def login():
    data = request.json
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE email=?", (email,))
    user = cursor.fetchone()
    conn.close()

    if user and verify_password(user["password"], password):
        session["user_name"] = user["name"]
        session["role"] = user["role"]
        session["user_id"] = user["id"]

        if needs_rehash(user["password"]):
            conn = connect_db()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE users SET password=? WHERE id=?",
                (hash_password(password), user["id"]),
            )
            conn.commit()
            conn.close()

        return jsonify({
            "success": True,
            "name": user["name"],
            "role": user["role"],
        })

    return jsonify({"success": False})


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# ---------- User routes ----------

@app.route("/dashboard")
@login_required()
def dashboard():
    user_name = session["user_name"]
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE user_name=?", (user_name,)
    )
    total_applications = cursor.fetchone()[0]
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE user_name=? AND decision='APPROVED'",
        (user_name,),
    )
    approved = cursor.fetchone()[0]
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE user_name=? AND decision='REJECTED'",
        (user_name,),
    )
    rejected = cursor.fetchone()[0]
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE user_name=? AND decision='MANUAL REVIEW'",
        (user_name,),
    )
    manual_review = cursor.fetchone()[0]
    cursor.execute(
        "SELECT COUNT(*) FROM applications WHERE user_name=? AND decision='CONDITIONAL'",
        (user_name,),
    )
    conditional = cursor.fetchone()[0]
    conn.close()
    return render_template(
        "dashboard.html",
        total_applications=total_applications,
        approved=approved,
        rejected=rejected,
        manual_review=manual_review,
        conditional=conditional,
    )


@app.route("/application")
@login_required()
def application():
    return render_template("application.html", username=session["user_name"])


@app.route("/evaluate", methods=["POST"])
@login_required()
def evaluate():
    errors = validate_application_form(request.form)
    if errors:
        flash(errors[0], "error")
        return redirect(url_for("application"))

    result = evaluate_loan(request.form)
    conn = connect_db()
    cursor = conn.cursor()
    app_id = save_application(cursor, session["user_name"], request.form, result)
    conn.commit()
    conn.close()

    return render_template("result.html", result=result, application_id=app_id)


@app.route("/my-report")
@login_required()
def my_report():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, loan_amount, income, decision, certainty_factor, created_at FROM applications WHERE user_name=? ORDER BY id DESC",
        (session["user_name"],),
    )
    applications = cursor.fetchall()
    conn.close()
    return render_template("my_report.html", applications=applications)


@app.route("/application/detail/<int:app_id>")
@login_required()
def application_detail(app_id):
    app_record = get_application_by_id(app_id, session["user_name"])
    if not app_record:
        flash("Application not found.", "error")
        return redirect(url_for("my_report"))
    return render_template("application_detail.html", app=app_record)


@app.route("/my-report/pdf/<int:app_id>")
@login_required()
def my_report_pdf(app_id):
    app_record = get_application_by_id(app_id, session["user_name"])
    if not app_record:
        flash("Application not found.", "error")
        return redirect(url_for("my_report"))
    os.makedirs("static/reports", exist_ok=True)
    file_path = f"static/reports/app_{app_id}.pdf"
    build_application_pdf(app_record, file_path)
    return send_file(file_path, as_attachment=True, download_name=f"loan_report_{app_id}.pdf")


@app.route("/my-chart")
@login_required()
def my_chart():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT decision, COUNT(*) as total FROM applications WHERE user_name=? GROUP BY decision",
        (session["user_name"],),
    )
    data = cursor.fetchall()
    conn.close()
    labels = [row["decision"] for row in data]
    values = [row["total"] for row in data]
    return render_template("my_chart.html", labels=labels, values=values)


@app.route("/rules")
@login_required()
def rules_page():
    return render_template("rules.html", rules=rules_for_display(), rules_count=len(RULES))


# ---------- Admin routes ----------

@app.route("/admin-dashboard")
@login_required(role="admin")
def admin_dashboard_page():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM applications")
    total = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM applications WHERE decision='APPROVED'")
    approved = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM applications WHERE decision='REJECTED'")
    rejected = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM applications WHERE decision='MANUAL REVIEW'")
    manual_review = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM applications WHERE decision='CONDITIONAL'")
    conditional = cursor.fetchone()[0]
    conn.close()
    return render_template(
        "admin_dashboard.html",
        total=total,
        approved=approved,
        rejected=rejected,
        manual_review=manual_review,
        conditional=conditional,
    )


@app.route("/admin")
@login_required(role="admin")
def admin_applications():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        """
        SELECT id, user_name, age, credit_score, income, loan_amount,
               employment_type, decision, certainty_factor, created_at
        FROM applications ORDER BY id DESC
        """
    )
    applications = cursor.fetchall()
    conn.close()
    return render_template("admin.html", applications=applications)


@app.route("/admin/application/<int:app_id>")
@login_required(role="admin")
def admin_application_detail(app_id):
    app_record = get_application_by_id(app_id)
    if not app_record:
        flash("Application not found.", "error")
        return redirect(url_for("admin_applications"))
    return render_template(
        "application_detail.html",
        app=app_record,
        is_admin=True,
    )


@app.route("/admin/application/<int:app_id>/decision", methods=["POST"])
@login_required(role="admin")
def admin_update_decision(app_id):
    new_decision = request.form.get("decision", "").upper()
    if new_decision not in ("APPROVED", "REJECTED", "CONDITIONAL"):
        flash("Invalid decision.", "error")
        return redirect(url_for("admin_application_detail", app_id=app_id))

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT decision FROM applications WHERE id=?", (app_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        flash("Application not found.", "error")
        return redirect(url_for("admin_applications"))

    if row["decision"] not in ("MANUAL REVIEW", "CONDITIONAL"):
        conn.close()
        flash("Only MANUAL REVIEW or CONDITIONAL applications can be updated.", "error")
        return redirect(url_for("admin_application_detail", app_id=app_id))

    cursor.execute(
        "UPDATE applications SET decision=? WHERE id=?",
        (new_decision, app_id),
    )
    conn.commit()
    conn.close()
    flash(f"Application marked as {new_decision}.", "success")
    return redirect(url_for("admin_application_detail", app_id=app_id))


@app.route("/charts")
@login_required(role="admin")
def charts():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT decision, COUNT(*) as total FROM applications GROUP BY decision"
    )
    data = cursor.fetchall()
    conn.close()
    labels = [row["decision"] for row in data]
    values = [row["total"] for row in data]
    return render_template("charts.html", labels=labels, values=values)


@app.route("/report")
@login_required(role="admin")
def generate_report():
    file_path = "loan_report.pdf"
    doc = SimpleDocTemplate(file_path, pagesize=letter)
    styles = getSampleStyleSheet()
    content = [
        Paragraph("Loan Approval Expert System Report", styles["Title"]),
        Spacer(1, 20),
    ]

    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM applications ORDER BY id DESC LIMIT 20")
    applications = cursor.fetchall()
    conn.close()

    for app_row in applications:
        app = parse_application_row(app_row)
        text = f"""
        <b>Name:</b> {app['user_name']}<br/>
        <b>Age:</b> {app['age']}<br/>
        <b>Credit Score:</b> {app['credit_score']}<br/>
        <b>Income:</b> {app['income']}<br/>
        <b>Loan Amount:</b> {app['loan_amount']}<br/>
        <b>Term:</b> {app.get('loan_term', 60)} months<br/>
        <b>Employment:</b> {app.get('employment_type', '')}<br/>
        <b>Decision:</b> {app['decision']}<br/>
        <b>CF:</b> {app['certainty_factor']}<br/><br/>
        """
        content.append(Paragraph(text, styles["BodyText"]))
        content.append(Spacer(1, 12))

    doc.build(content)
    return send_file(file_path, as_attachment=True)


@app.route("/admin/seed-demo")
@login_required(role="admin")
def seed_demo():
    from seed_data import seed_demo_applications

    result = seed_demo_applications()
    if result["skipped"]:
        flash(
            "Demo applications already loaded. No duplicates added.",
            "success",
        )
    else:
        flash(
            f"Demo data added: {result['applications_added']} applications, "
            f"{result['users_added']} new users.",
            "success",
        )
    return redirect(url_for("admin_applications"))


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
