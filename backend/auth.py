
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user

from backend.extensions import db
from backend.models.user import User


auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# USER REGISTRATION
@auth_bp.route("/register", methods=["GET", "POST"])
def register_page():

    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not all([name, email, password, confirm_password]):
            flash("Please fill in all required fields.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
            return render_template("register.html")

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email is already registered.", "danger")
            return render_template("register.html")

        user = User(
            name=name,
            email=email,
            phone=phone,
            role="user"
        )

        user.set_password(password)

        try:
            db.session.add(user)
            db.session.commit()

            flash("Registration successful. Please login.", "success")
            return redirect(url_for("auth.login_page"))

        except Exception:
            db.session.rollback()
            flash("Registration failed. Please try again.", "danger")

    return render_template("register.html")


# USER LOGIN
@auth_bp.route("/login", methods=["GET", "POST"])
def login_page():

    if current_user.is_authenticated:
        return redirect(url_for("main.home"))

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if user and user.password_hash and user.check_password(password):

            login_user(user)

            flash("Login successful!", "success")

            return redirect(url_for("main.home"))

        flash("Invalid email or password. Please register again or reset your password.", "danger")

    return render_template("login.html")


# USER PROFILE
@auth_bp.route("/profile")
@login_required
def profile_page():

    return render_template("profile.html")


# USER LOGOUT
@auth_bp.route("/logout")
@login_required
def logout():

    logout_user()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("main.home"))
