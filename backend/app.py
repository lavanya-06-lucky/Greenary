
from pathlib import Path
from flask import Flask

from backend.config import Config
from backend.extensions import db, login_manager

from backend import models
from backend.models.user import User

from backend.main import main_bp
from backend.auth import auth_bp
from backend.plant_routes import plants_bp
from backend.disease_routes import disease_bp
from backend.shop_routes import shop_bp
from backend.garden_routes import garden_bp
from backend.contact_routes import contact_bp
from backend.admin_routes import admin_bp
from backend.chatbot_routes import chatbot_bp

BASE_DIR = Path(__file__).resolve().parent.parent


def create_app():

    app = Flask(
        __name__,
        template_folder=str(BASE_DIR / "frontend" / "templates"),
        static_folder=str(BASE_DIR / "frontend" / "static")
    )

    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(plants_bp)
    app.register_blueprint(disease_bp)
    app.register_blueprint(shop_bp)
    app.register_blueprint(garden_bp)
    app.register_blueprint(contact_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(chatbot_bp)

    with app.app_context():
        db.create_all()

    return app
