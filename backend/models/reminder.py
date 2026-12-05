
from backend.extensions import db


class Reminder(db.Model):

    __tablename__ = "reminders"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )

    plant_id = db.Column(
        db.Integer,
        db.ForeignKey("plants.id"),
        nullable=True
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    reminder_type = db.Column(
        db.String(100),
        nullable=False
    )

    reminder_date = db.Column(
        db.Date,
        nullable=False
    )

    reminder_time = db.Column(
        db.Time,
        nullable=True
    )

    notes = db.Column(
        db.Text,
        nullable=True
    )

    is_completed = db.Column(
        db.Boolean,
        default=False
    )

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )

    user = db.relationship(
        "User",
        backref="reminders"
    )

    plant = db.relationship("Plant")
