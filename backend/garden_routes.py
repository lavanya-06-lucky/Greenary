
from datetime import date, datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user

from backend.extensions import db
from backend.models.garden import Garden
from backend.models.reminder import Reminder


garden_bp = Blueprint("garden", __name__, url_prefix="/garden")


@garden_bp.route("/")
@login_required
def my_garden_page():
    garden_plants = Garden.query.filter_by(
        user_id=current_user.id
    ).all()

    return render_template(
        "my_garden.html",
        garden_plants=garden_plants
    )


@garden_bp.route("/reminders")
@login_required
def reminders_page():

    garden_plants = Garden.query.filter_by(
        user_id=current_user.id
    ).all()

    reminders = Reminder.query.filter_by(
        user_id=current_user.id
    ).order_by(
        Reminder.reminder_date.asc(),
        Reminder.reminder_time.asc()
    ).all()

    return render_template(
        "reminders.html",
        garden_plants=garden_plants,
        reminders=reminders,
        today=date.today().isoformat()
    )


@garden_bp.route("/reminders/add", methods=["POST"])
@login_required
def add_reminder():

    title = request.form.get("title", "").strip()
    plant_id = request.form.get("plant_id")
    reminder_type = request.form.get("reminder_type")
    reminder_date = request.form.get("reminder_date")
    reminder_time = request.form.get("reminder_time")
    notes = request.form.get("notes", "").strip()

    if not all([
        title,
        plant_id,
        reminder_type,
        reminder_date,
        reminder_time
    ]):
        flash("Please fill all required fields.", "error")
        return redirect(url_for("garden.reminders_page"))

    try:
        plant_id = int(plant_id)

        garden_plant = Garden.query.filter_by(
            user_id=current_user.id,
            plant_id=plant_id
        ).first()

        if not garden_plant:
            flash("Please select a plant from your garden.", "error")
            return redirect(url_for("garden.reminders_page"))

        selected_date = datetime.strptime(
            reminder_date, "%Y-%m-%d"
        ).date()

        selected_time = datetime.strptime(
            reminder_time, "%H:%M"
        ).time()

        if selected_date < date.today():
            flash("Please select today or a future date.", "error")
            return redirect(url_for("garden.reminders_page"))

        reminder = Reminder(
            user_id=current_user.id,
            plant_id=plant_id,
            title=title,
            reminder_type=reminder_type,
            reminder_date=selected_date,
            reminder_time=selected_time,
            notes=notes,
            is_completed=False
        )

        db.session.add(reminder)
        db.session.commit()

        flash("Reminder added successfully!", "success")

    except Exception:
        db.session.rollback()
        flash("Unable to add reminder. Please try again.", "error")

    return redirect(url_for("garden.reminders_page"))


@garden_bp.route("/reminders/complete/<int:reminder_id>", methods=["POST"])
@login_required
def complete_reminder(reminder_id):

    reminder = Reminder.query.filter_by(
        id=reminder_id,
        user_id=current_user.id
    ).first_or_404()

    reminder.is_completed = True

    try:
        db.session.commit()
        flash("Reminder marked as completed!", "success")
    except Exception:
        db.session.rollback()
        flash("Unable to update reminder.", "error")

    return redirect(url_for("garden.reminders_page"))


@garden_bp.route("/reminders/delete/<int:reminder_id>", methods=["POST"])
@login_required
def delete_reminder(reminder_id):

    reminder = Reminder.query.filter_by(
        id=reminder_id,
        user_id=current_user.id
    ).first_or_404()

    try:
        db.session.delete(reminder)
        db.session.commit()
        flash("Reminder deleted successfully!", "success")
    except Exception:
        db.session.rollback()
        flash("Unable to delete reminder.", "error")

    return redirect(url_for("garden.reminders_page"))


@garden_bp.route("/orders")
@login_required
def orders_page():
    return render_template("orders.html")
