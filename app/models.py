"""
Database models for Suceava Hospital System
SECURE: Updated with password hashing and security improvements
"""

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()


class User(db.Model):
    """
    User model for authentication with secure password hashing
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    # SECURE: Changed to password_hash for hashed passwords
    password_hash = db.Column(db.String(256), nullable=False)
    # Keep old password field for migration compatibility (will be removed later)
    password = db.Column(db.String(100), nullable=True)
    role = db.Column(db.String(20), nullable=False, default='nurse')  # admin, doctor, nurse

    # Additional security fields
    must_change_password = db.Column(db.Boolean, default=True)
    failed_login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)

    def set_password(self, password):
        """Hash password using pbkdf2:sha256"""
        self.password_hash = generate_password_hash(
            password,
            method='pbkdf2:sha256',
            salt_length=16
        )

    def check_password(self, password):
        """Verify password against hash"""
        # If password_hash exists, use it
        if self.password_hash:
            return check_password_hash(self.password_hash, password)
        # Fallback for migration: check plaintext password
        elif self.password:
            return self.password == password
        return False

    def is_locked(self):
        """Check if account is locked due to failed login attempts"""
        if self.locked_until and self.locked_until > datetime.utcnow():
            return True
        return False

    def __repr__(self):
        return f'<User {self.username}>'


class Patient(db.Model):
    """
    Patient model containing sensitive medical information

    VULNERABILITY: No encryption at rest, sequential IDs enable enumeration
    """
    __tablename__ = 'patients'

    id = db.Column(db.Integer, primary_key=True)  # VULNERABILITY: Sequential IDs
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.String(20), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    ssn = db.Column(db.String(20), nullable=False)  # VULNERABILITY: No encryption
    address = db.Column(db.String(200))
    city = db.Column(db.String(50))
    state = db.Column(db.String(2))
    zip_code = db.Column(db.String(10))
    phone = db.Column(db.String(50))  # Increased to accommodate extensions
    email = db.Column(db.String(100))
    blood_type = db.Column(db.String(5))
    allergies = db.Column(db.Text)
    current_medications = db.Column(db.Text)
    medical_history = db.Column(db.Text)
    last_visit = db.Column(db.String(20))
    assigned_doctor = db.Column(db.String(100))
    insurance_provider = db.Column(db.String(100))
    insurance_policy = db.Column(db.String(50))
    emergency_contact_name = db.Column(db.String(100))
    emergency_contact_relationship = db.Column(db.String(50))
    emergency_contact_phone = db.Column(db.String(50))  # Increased
    notes = db.Column(db.Text)  # VULNERABILITY: Will allow XSS injection

    def __repr__(self):
        return f'<Patient {self.full_name}>'

    def to_dict(self):
        """Convert patient to dictionary (VULNERABILITY: Exposes all sensitive data)"""
        return {
            'id': self.id,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.full_name,
            'date_of_birth': self.date_of_birth,
            'age': self.age,
            'ssn': self.ssn,  # VULNERABILITY: Full SSN exposed, no masking
            'address': self.address,
            'city': self.city,
            'state': self.state,
            'zip_code': self.zip_code,
            'phone': self.phone,
            'email': self.email,
            'blood_type': self.blood_type,
            'allergies': self.allergies,
            'current_medications': self.current_medications,
            'medical_history': self.medical_history,
            'last_visit': self.last_visit,
            'assigned_doctor': self.assigned_doctor,
            'insurance_provider': self.insurance_provider,
            'insurance_policy': self.insurance_policy,
            'emergency_contact': {
                'name': self.emergency_contact_name,
                'relationship': self.emergency_contact_relationship,
                'phone': self.emergency_contact_phone
            },
            'notes': self.notes
        }
