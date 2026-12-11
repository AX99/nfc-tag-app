from flask import Flask

from src.config import FIREBASE_DB_ID
from src.firebase_init.firebase_init import initialize_firebase
from src.firebase_manager import FirebaseManager
from src.routes.base_routes import base_routes  # Import base_routes
from src.routes.finder_routes import finder_routes  # Import finder_routes
from src.routes.tag_routes import tag_routes


def create_app(config_object=None, db=None):  # Optional config object and Firestore client
    app = Flask(__name__)

    # Load config from object, environment variables, or default values
    if config_object:
        app.config.from_object(config_object)
    app.config.from_envvar("APP_SETTINGS", silent=True)  # Load from environment
    if "FIREBASE_DB_ID" not in app.config:  # Default Value if not set
        app.config["FIREBASE_DB_ID"] = FIREBASE_DB_ID

    if db is None:
        db = initialize_firebase(app.config["FIREBASE_DB_ID"])
    app.db = db

    manager = FirebaseManager(db)
    app.manager = manager

    app.register_blueprint(base_routes)
    app.register_blueprint(tag_routes, url_prefix="/api")
    app.register_blueprint(finder_routes, url_prefix="/api")

    return app
