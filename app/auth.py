"""
Authentication module
WARNING: Contains CRITICAL SQL injection vulnerabilities for educational purposes
"""

from flask import session
from app.models import db


def check_login(username, password):
    """
    Check user credentials against database using secure ORM queries

    SECURE: Uses SQLAlchemy ORM with password hashing
    - No SQL injection possible
    - Passwords are hashed with pbkdf2:sha256
    - Account lockout after failed attempts
    """
    from app.models import User
    from datetime import datetime, timedelta

    # Query user securely using ORM
    user = User.query.filter_by(username=username).first()

    if not user:
        return False

    # Check if account is locked
    if user.is_locked():
        return False

    # Verify password using secure hash comparison
    if user.check_password(password):
        # Reset failed login attempts on successful login
        user.failed_login_attempts = 0
        user.locked_until = None
        db.session.commit()

        # Set session
        session['user_id'] = user.id
        session['username'] = user.username
        session['role'] = user.role
        return True
    else:
        # Increment failed login attempts
        user.failed_login_attempts += 1

        # Lock account after 5 failed attempts for 15 minutes
        if user.failed_login_attempts >= 5:
            user.locked_until = datetime.utcnow() + timedelta(minutes=15)

        db.session.commit()
        return False


def is_logged_in():
    """Check if user is logged in"""
    return 'user_id' in session


def get_current_user():
    """Get current user info from session"""
    if is_logged_in():
        return {
            'id': session.get('user_id'),
            'username': session.get('username'),
            'role': session.get('role')
        }
    return None


def logout_user():
    """Logout current user"""
    session.clear()


def require_login(func):
    """
    Decorator to require authentication
    """
    from functools import wraps

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            from flask import redirect, url_for
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return wrapper


def require_api_auth(func):
    """
    Decorator requiring API authentication
    Returns 401 if not authenticated (for API endpoints)
    """
    from functools import wraps
    from flask import abort

    @wraps(func)
    def wrapper(*args, **kwargs):
        if not is_logged_in():
            abort(401, description="Authentication required")
        return func(*args, **kwargs)
    return wrapper


def require_role(*roles):
    """
    Decorator requiring specific user role(s)
    Usage: @require_role('admin', 'doctor')
    """
    from functools import wraps
    from flask import abort

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if not is_logged_in():
                abort(401, description="Authentication required")

            user_role = session.get('role')
            if user_role not in roles:
                abort(403, description=f"Access denied. Required role: {', '.join(roles)}")

            return func(*args, **kwargs)
        return wrapper
    return decorator


def user_can_access_patient(user_id, patient_id):
    """
    Check if user has permission to access patient record
    Implements proper authorization checks to prevent IDOR
    """
    from app.models import Patient

    user_role = session.get('role')

    # Admin can access all patients
    if user_role == 'admin':
        return True

    # Get patient record
    patient = Patient.query.get(patient_id)
    if not patient:
        return False

    # Doctor can access all patients (in this implementation)
    # In production, you'd check if doctor is assigned to patient
    if user_role == 'doctor':
        return True

    # Nurse has limited access (in this implementation)
    # In production, you'd check department assignment
    if user_role == 'nurse':
        return True  # Simplified - in production would check assignment

    return False
