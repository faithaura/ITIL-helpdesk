from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_migrate import Migrate
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Initialize Flask extensions (Singletons)
db = SQLAlchemy()
bcrypt = Bcrypt()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'
login_manager.session_protection = 'strong'
migrate = Migrate()

def create_app():
    """Application factory pattern for creating the Flask app."""
    app = Flask(__name__, static_folder="static", template_folder="templates")

    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'unsafe-dev-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv(
        'SQLALCHEMY_DATABASE_URI',
        'mysql+pymysql://root:password@localhost/helpdesk_db'
    )
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Initialize extensions
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Import and register blueprints
    from app.routes.auth import auth_bp
    from app.routes.main import main_bp
    from app.routes.admin import admin_bp
    from app.routes.incident import incident_bp   # ✅ Add here
    from app.routes.staff import staff_bp
    from app.routes.user import user_bp  

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(incident_bp)
    app.register_blueprint(staff_bp)           # ✅ Register before return
    app.register_blueprint(user_bp)
    # Import models and create tables
    with app.app_context():
        from app import models
        db.create_all()

    return app
