#!/usr/bin/env python3
"""
Initialize the database with users and patient data
WARNING: Contains intentional security vulnerabilities for educational purposes
"""

import json
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app
from app.models import db, User, Patient


def init_database():
    """Initialize database with tables, users, and patient data"""
    app = create_app()

    with app.app_context():
        print("Dropping existing tables...")
        db.drop_all()

        print("Creating database tables...")
        db.create_all()

        # Create default users
        # VULNERABILITY: Plaintext passwords (should use hashing)
        users = [
            User(username='admin', password='admin', role='admin'),
            User(username='doctor', password='doctor123', role='doctor'),
            User(username='nurse', password='nurse123', role='nurse'),
        ]

        print("Creating default users...")
        for user in users:
            db.session.add(user)
            print(f"  ✓ Created user: {user.username} / {user.password} (role: {user.role})")

        # Load patient data
        print("\nLoading patient data...")
        patients_file = os.path.join(os.path.dirname(__file__), 'patients.json')

        with open(patients_file, 'r') as f:
            patients_data = json.load(f)

        # Insert patients
        for patient_data in patients_data:
            patient = Patient(
                id=patient_data['id'],
                first_name=patient_data['first_name'],
                last_name=patient_data['last_name'],
                full_name=patient_data['full_name'],
                date_of_birth=patient_data['date_of_birth'],
                age=patient_data['age'],
                ssn=patient_data['ssn'],
                address=patient_data['address'],
                city=patient_data['city'],
                state=patient_data['state'],
                zip_code=patient_data['zip_code'],
                phone=patient_data['phone'],
                email=patient_data['email'],
                blood_type=patient_data['blood_type'],
                allergies=patient_data['allergies'],
                current_medications=patient_data['current_medications'],
                medical_history=patient_data['medical_history'],
                last_visit=patient_data['last_visit'],
                assigned_doctor=patient_data['assigned_doctor'],
                insurance_provider=patient_data['insurance_provider'],
                insurance_policy=patient_data['insurance_policy'],
                emergency_contact_name=patient_data['emergency_contact']['name'],
                emergency_contact_relationship=patient_data['emergency_contact']['relationship'],
                emergency_contact_phone=patient_data['emergency_contact']['phone'],
                notes=patient_data['notes']
            )
            db.session.add(patient)

        db.session.commit()
        print(f"  ✓ Loaded {len(patients_data)} patient records")

        print("\n✓ Database initialization complete!")
        print("\n=== Default Credentials (INTENTIONALLY VULNERABLE) ===")
        print("Admin:  admin / admin")
        print("Doctor: doctor / doctor123")
        print("Nurse:  nurse / nurse123")
        print("\nWARNING: These credentials are intentionally weak for testing!")


if __name__ == '__main__':
    init_database()
