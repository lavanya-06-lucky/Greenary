
from backend.extensions import db


class Plant(db.Model):

    __tablename__ = "plants"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(150), nullable=False)

    category = db.Column(db.String(100), nullable=False)

    description = db.Column(db.Text, nullable=True)

    price = db.Column(db.Numeric(10, 2), nullable=False, default=0.00)

    sunlight = db.Column(db.String(150), nullable=True)

    watering = db.Column(db.String(150), nullable=True)

    soil_type = db.Column(db.String(150), nullable=True)

    temperature = db.Column(db.String(100), nullable=True)

    care_instructions = db.Column(db.Text, nullable=True)

    image = db.Column(db.String(255), nullable=True)

    created_at = db.Column(
        db.DateTime,
        server_default=db.func.current_timestamp()
    )
