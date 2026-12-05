
from flask import Blueprint, render_template, request, redirect, url_for, flash

from backend.extensions import db
from backend.models.contact import Contact

contact_bp = Blueprint("contact", __name__, url_prefix="/contact")


@contact_bp.route("/", methods=["GET", "POST"])
def contact_page():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not all([name, email, subject, message]):
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("contact.contact_page"))

        contact = Contact(
            name=name,
            email=email,
            phone=phone,
            subject=subject,
            message=message
        )

        db.session.add(contact)
        db.session.commit()

        flash("Your message has been submitted successfully!", "success")
        return redirect(url_for("contact.contact_page"))

    return render_template("contact.html")
