"""
Application configuration
SECURE: Updated with proper secrets management
"""

import os
from dotenv import load_dotenv

load_dotenv()


def get_secret(secret_name, default=None):
    """
    Get secret from Docker secret file or environment variable

    Priority:
    1. Docker secret file (/run/secrets/<name>)
    2. Environment variable with _FILE suffix
    3. Direct environment variable
    4. Default value
    """
    # Try Docker secret file first
    secret_file = f'/run/secrets/{secret_name.lower()}'
    if os.path.exists(secret_file):
        with open(secret_file, 'r') as f:
            return f.read().strip()

    # Try environment variable with _FILE suffix
    env_file = os.getenv(f'{secret_name}_FILE')
    if env_file and os.path.exists(env_file):
        with open(env_file, 'r') as f:
            return f.read().strip()

    # Try direct environment variable
    env_value = os.getenv(secret_name)
    if env_value:
        return env_value

    # Return default or raise error
    if default is None:
        raise ValueError(f"Secret {secret_name} not found")
    return default


class Config:
    """
    Base configuration class with secure secret management
    """

    # SECURE: Get from environment/secrets
    SECRET_KEY = get_secret('SECRET_KEY', 'dev-secret-key-change-in-production')

    # Database configuration from secrets
    DATABASE_USER = get_secret('DB_USER', 'hospital_admin')
    DATABASE_PASSWORD = get_secret('DB_PASSWORD', 'changeme')
    DATABASE_HOST = get_secret('DB_HOST', 'localhost')
    DATABASE_NAME = get_secret('DB_NAME', 'hospital_db')

    # Build database URI securely
    if os.getenv('DB_HOST'):
        # Docker environment with MySQL
        SQLALCHEMY_DATABASE_URI = (
            f'mysql+pymysql://{DATABASE_USER}:{DATABASE_PASSWORD}'
            f'@{DATABASE_HOST}:3306/{DATABASE_NAME}'
        )
    else:
        # Local development with SQLite
        SQLALCHEMY_DATABASE_URI = 'sqlite:///hospital.db'

    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # SECURE: Debug mode from environment
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 'yes')

    # SECURE: CSRF protection enabled
    WTF_CSRF_ENABLED = True
    WTF_CSRF_TIME_LIMIT = None  # Or set to 3600 for 1 hour

    # File upload settings with security
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max
    UPLOAD_FOLDER = 'app/static/uploads'
    ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg'}  # Removed executable types

    # Session security
    SESSION_COOKIE_SECURE = True  # HTTPS only
    SESSION_COOKIE_HTTPONLY = True  # No JavaScript access
    SESSION_COOKIE_SAMESITE = 'Lax'  # CSRF protection
    PERMANENT_SESSION_LIFETIME = 1800  # 30 minutes

    # Security headers (Flask-Talisman will handle)
    SECURITY_HEADERS = {
        'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'X-XSS-Protection': '1; mode=block',
    }


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    SESSION_COOKIE_SECURE = False  # Allow HTTP for local development


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    TESTING = False

    # Production-specific settings
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Strict'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
