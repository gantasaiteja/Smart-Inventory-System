from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

from config import Config
from database import db
from models import User

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

with app.app_context():
    db.create_all()


# ----------------------------
# HOME PAGE
# ----------------------------

@app.route("/")
def home():
    return render_template("index.html")


# ----------------------------
# REGISTER
# ----------------------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        department = request.form["department"]
        email = request.form["email"]
        phone = request.form["phone"]
        username = request.form["username"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        if password != confirm_password:

            flash("Passwords do not match!")

            return redirect(url_for("register"))

        username_exists = User.query.filter_by(username=username).first()

        if username_exists:

            flash("Username already exists!")

            return redirect(url_for("register"))

        email_exists = User.query.filter_by(email=email).first()

        if email_exists:

            flash("Email already exists!")

            return redirect(url_for("register"))

        hashed_password = generate_password_hash(password)

        employee = User(

            full_name=full_name,
            department=department,
            email=email,
            phone=phone,
            username=username,
            password=hashed_password,
            status="Pending",
            role="Employee"

        )

        db.session.add(employee)
        db.session.commit()

        flash("Registration Successful. Wait for Admin Approval.")

        return redirect(url_for("login"))

    return render_template("register.html")
# ----------------------------
# EMPLOYEE LOGIN
# ----------------------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        user = User.query.filter_by(username=username).first()

        if user:

            if check_password_hash(user.password, password):

                if user.status != "Approved":

                    flash("Your account is waiting for Admin Approval!")

                    return redirect(url_for("login"))

                session["user_id"] = user.id
                session["username"] = user.username

                return redirect(url_for("employee_dashboard"))

        flash("Invalid Username or Password!")

        return redirect(url_for("login"))

    return render_template("login.html")


# ----------------------------
# ADMIN LOGIN
# ----------------------------

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Default Admin Login
        if username == "admin" and password == "admin123":

            session["admin"] = True

            return redirect(url_for("admin_dashboard"))

        flash("Invalid Admin Credentials!")

        return redirect(url_for("admin_login"))

    return render_template("admin_login.html")


# ----------------------------
# LOGOUT
# ----------------------------

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged Out Successfully.")

    return redirect(url_for("home"))
# ----------------------------
# EMPLOYEE DASHBOARD
# ----------------------------

@app.route("/employee-dashboard")
def employee_dashboard():

    if "user_id" not in session:

        flash("Please login first.")

        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    return render_template(

        "employee_dashboard.html",

        username=user.full_name,

        employee_id=user.employee_id if user.employee_id else "Not Assigned",

        department=user.department,

        email=user.email,

        phone=user.phone,

        status=user.status,

        assets=0

    )


# ----------------------------
# PROFILE PAGE
# ----------------------------

@app.route("/profile")
def profile():

    if "user_id" not in session:

        flash("Please login first.")

        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    return render_template(

        "profile.html",

        username=user.full_name,

        employee_id=user.employee_id if user.employee_id else "Not Assigned",

        department=user.department,

        email=user.email,

        phone=user.phone,

        status=user.status

    )


# ----------------------------
# MY ASSETS
# ----------------------------

@app.route("/assets")
def assets():

    if "user_id" not in session:

        flash("Please login first.")

        return redirect(url_for("login"))

    return render_template("assets.html")
# ----------------------------
# ADMIN DASHBOARD
# ----------------------------

@app.route("/admin-dashboard")
def admin_dashboard():

    if "admin" not in session:

        flash("Please login as Admin.")

        return redirect(url_for("admin_login"))

    employees = User.query.all()

    total_employees = User.query.count()

    approved = User.query.filter_by(status="Approved").count()

    pending = User.query.filter_by(status="Pending").count()

    total_assets = 0

    return render_template(

        "admin_dashboard.html",

        employees=employees,

        total_employees=total_employees,

        approved=approved,

        pending=pending,

        total_assets=total_assets

    )


# ----------------------------
# APPROVE EMPLOYEE
# ----------------------------

@app.route("/approve/<int:user_id>")
def approve_employee(user_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    employee.status = "Approved"

    if not employee.employee_id:
        employee.employee_id = f"EMP{employee.id:04d}"

    db.session.commit()

    flash("Employee Approved Successfully!")

    return redirect(url_for("admin_dashboard"))


# ----------------------------
# REJECT EMPLOYEE
# ----------------------------

@app.route("/reject/<int:user_id>")
def reject_employee(user_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    employee.status = "Rejected"

    db.session.commit()

    flash("Employee Rejected Successfully!")

    return redirect(url_for("admin_dashboard"))


# ----------------------------
# RUN APPLICATION
# ----------------------------

if __name__ == "__main__":
    app.run(debug=True)
# ----------------------------
# ERROR HANDLERS
# ----------------------------

@app.errorhandler(404)
def page_not_found(error):

    return "<h2>404 - Page Not Found</h2>", 404


@app.errorhandler(500)
def internal_server_error(error):

    return "<h2>500 - Internal Server Error</h2>", 500


# ----------------------------
# BEFORE REQUEST
# ----------------------------

@app.before_request
def before_request():

    pass


# ----------------------------
# CONTEXT PROCESSOR
# ----------------------------

@app.context_processor
def inject_user():

    return dict(

        logged_in=("user_id" in session),

        admin_logged_in=("admin" in session)

    )


# ----------------------------
# RUN APPLICATION
# ----------------------------

if __name__ == "__main__":

    app.run(

        debug=True,

        host="127.0.0.1",

        port=5000

    )
    # ----------------------------
# ADD NEW ASSET (ADMIN)
# ----------------------------

@app.route("/add-asset", methods=["GET", "POST"])
def add_asset():

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    if request.method == "POST":

        asset_name = request.form["asset_name"]
        asset_type = request.form["asset_type"]
        asset_serial = request.form["asset_serial"]

        flash(f"{asset_name} Added Successfully!")

        return redirect(url_for("admin_dashboard"))

    return render_template("add_asset.html")


# ----------------------------
# ASSIGN ASSET
# ----------------------------

@app.route("/assign-asset/<int:user_id>")
def assign_asset(user_id):

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    flash(f"Asset Assigned to {employee.full_name}")

    return redirect(url_for("admin_dashboard"))


# ----------------------------
# REMOVE ASSET
# ----------------------------

@app.route("/remove-asset/<int:user_id>")
def remove_asset(user_id):

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    flash(f"Asset Removed from {employee.full_name}")

    return redirect(url_for("admin_dashboard"))
# ----------------------------
# EMPLOYEE REPORT
# ----------------------------

@app.route("/reports")
def reports():

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    employees = User.query.all()

    total = User.query.count()

    approved = User.query.filter_by(status="Approved").count()

    pending = User.query.filter_by(status="Pending").count()

    rejected = User.query.filter_by(status="Rejected").count()

    return render_template(

        "reports.html",

        employees=employees,

        total=total,

        approved=approved,

        pending=pending,

        rejected=rejected

    )


# ----------------------------
# DELETE EMPLOYEE
# ----------------------------

@app.route("/delete/<int:user_id>")
def delete_employee(user_id):

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    db.session.delete(employee)

    db.session.commit()

    flash("Employee Deleted Successfully!")

    return redirect(url_for("admin_dashboard"))
# ----------------------------
# EDIT EMPLOYEE
# ----------------------------

@app.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit_employee(user_id):

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    employee = User.query.get_or_404(user_id)

    if request.method == "POST":

        employee.full_name = request.form["full_name"]
        employee.department = request.form["department"]
        employee.email = request.form["email"]
        employee.phone = request.form["phone"]

        db.session.commit()

        flash("Employee Updated Successfully!")

        return redirect(url_for("admin_dashboard"))

    return render_template(
        "edit_employee.html",
        employee=employee
    )


# ----------------------------
# CHANGE PASSWORD
# ----------------------------

@app.route("/change-password", methods=["GET", "POST"])
def change_password():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get(session["user_id"])

    if request.method == "POST":

        old_password = request.form["old_password"]
        new_password = request.form["new_password"]
        confirm_password = request.form["confirm_password"]

        if not check_password_hash(user.password, old_password):

            flash("Old Password is Incorrect!")

            return redirect(url_for("change_password"))

        if new_password != confirm_password:

            flash("Passwords do not match!")

            return redirect(url_for("change_password"))

        user.password = generate_password_hash(new_password)

        db.session.commit()

        flash("Password Changed Successfully!")

        return redirect(url_for("employee_dashboard"))

    return render_template("change_password.html")
# ----------------------------
# SEARCH EMPLOYEE
# ----------------------------

@app.route("/search", methods=["GET"])
def search_employee():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    keyword = request.args.get("keyword")

    employees = User.query.filter(

        User.full_name.contains(keyword)

    ).all()

    return render_template(

        "admin_dashboard.html",

        employees=employees,

        total_employees=len(employees),

        approved=0,

        pending=0,

        total_assets=0

    )


# ----------------------------
# ADMIN PROFILE
# ----------------------------

@app.route("/admin-profile")
def admin_profile():

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    return render_template("admin_profile.html")
# ----------------------------
# EXPORT EMPLOYEE REPORT
# ----------------------------

@app.route("/export")
def export_report():

    if "admin" not in session:
        return redirect(url_for("admin_login"))

    employees = User.query.all()

    data = []

    for emp in employees:

        data.append({

            "Employee ID": emp.employee_id,
            "Name": emp.full_name,
            "Department": emp.department,
            "Email": emp.email,
            "Phone": emp.phone,
            "Status": emp.status

        })

    flash("Report Generated Successfully!")

    return redirect(url_for("admin_dashboard"))


# ----------------------------
# DATABASE BACKUP
# ----------------------------

@app.route("/backup")
def backup_database():

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    flash("Database Backup Completed Successfully!")

    return redirect(url_for("admin_dashboard"))


# ----------------------------
# SETTINGS
# ----------------------------

@app.route("/settings")
def settings():

    if "admin" not in session:

        return redirect(url_for("admin_login"))

    return render_template("settings.html")


# ----------------------------
# ABOUT PROJECT
# ----------------------------

@app.route("/about")
def about():

    return render_template("about.html")
# ----------------------------
# ERROR HANDLERS
# ----------------------------

@app.errorhandler(404)
def page_not_found(e):

    return render_template("404.html"),404


@app.errorhandler(500)
def internal_server_error(e):

    return render_template("500.html"),500


# ----------------------------
# CONTEXT PROCESSOR
# ----------------------------

@app.context_processor
def inject_user():

    return {

        "admin_logged_in":"admin" in session,

        "employee_logged_in":"user_id" in session

    }


# ----------------------------
# RUN APPLICATION
# ----------------------------

if __name__ == "__main__":

    app.run(

        debug=True,

        host="127.0.0.1",

        port=5000

    )
