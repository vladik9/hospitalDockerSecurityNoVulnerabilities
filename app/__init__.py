"""
Flask Application Factory
WARNING: Contains intentional security vulnerabilities for educational purposes
"""

from flask import Flask
from app.config import config
from app.models import db


def create_app(config_name='default'):
    """
    Create and configure the Flask application

    VULNERABILITY: Insecure default configuration
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)

    # Register blueprints/routes
    with app.app_context():
        from app import routes
        from app import auth

        # VULNERABILITY: No security headers configured
        # Missing: CSP, X-Frame-Options, X-Content-Type-Options, HSTS, etc.

    return app
