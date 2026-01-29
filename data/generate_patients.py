#!/usr/bin/env python3
"""
Generate synthetic patient data for the Suceava Hospital
 System
This data is completely fake and for educational purposes only.
"""

import json
from datetime import datetime, timedelta
import random
from faker import Faker

fake = Faker()
Faker.seed(12345)  # For reproducibility

# Medical data lists
BLOOD_TYPES = ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']
ALLERGIES = [
    'Penicillin', 'Latex', 'Peanuts', 'Shellfish', 'Sulfa drugs',
    'Aspirin', 'Iodine', 'Eggs', 'None known'
]
MEDICATIONS = [
    'Lisinopril 10mg daily', 'Metformin 500mg twice daily',
    'Atorvastatin 20mg daily', 'Levothyroxine 50mcg daily',
    'Amlodipine 5mg daily', 'Metoprolol 25mg twice daily',
    'Omeprazole 20mg daily', 'Albuterol inhaler as needed',
    'Sertraline 50mg daily', 'Gabapentin 300mg three times daily',
    'None'
]
DIAGNOSES = [
    'Type 2 Diabetes', 'Hypertension', 'Hyperlipidemia', 'Asthma',
    'GERD', 'Hypothyroidism', 'Osteoarthritis', 'Anxiety disorder',
    'Depression', 'Chronic back pain', 'Migraine', 'COPD',
    'Atrial fibrillation', 'No significant medical history'
]
DOCTORS = [
    'Dr. Sarah Smith', 'Dr. Michael Johnson', 'Dr. Emily Williams',
    'Dr. James Brown', 'Dr. Lisa Davis', 'Dr. Robert Miller'
]
INSURANCE_PROVIDERS = [
    'Blue Cross Blue Shield', 'United Healthcare', 'Aetna',
    'Cigna', 'Humana', 'Kaiser Permanente', 'Medicare', 'Medicaid'
]


def generate_ssn():
    """Generate a fake but realistic SSN"""
    area = random.randint(100, 899)
    group = random.randint(10, 99)
    serial = random.randint(1000, 9999)
    return f"{area:03d}-{group:02d}-{serial:04d}"


def generate_policy_number():
    """Generate a fake insurance policy number"""
    return f"{fake.random_uppercase_letter()}{fake.random_uppercase_letter()}{random.randint(100000, 999999)}"


def generate_patient(patient_id):
    """Generate a single patient record"""
    first_name = fake.first_name()
    last_name = fake.last_name()
    dob = fake.date_of_birth(minimum_age=1, maximum_age=95)

    # Calculate age
    today = datetime.now().date()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    # Generate last visit date (within last 2 years)
    days_ago = random.randint(1, 730)
    last_visit = today - timedelta(days=days_ago)

    # Emergency contact
    emergency_contact = {
        'name': fake.name(),
        'relationship': random.choice(['Spouse', 'Parent', 'Child', 'Sibling', 'Friend']),
        'phone': fake.phone_number()
    }

    patient = {
        'id': patient_id,
        'first_name': first_name,
        'last_name': last_name,
        'full_name': f"{first_name} {last_name}",
        'date_of_birth': dob.strftime('%Y-%m-%d'),
        'age': age,
        'ssn': generate_ssn(),
        'address': fake.street_address(),
        'city': fake.city(),
        'state': fake.state_abbr(),
        'zip_code': fake.zipcode(),
        'phone': fake.phone_number(),
        'email': f"{first_name.lower()}.{last_name.lower()}@example.com",
        'blood_type': random.choice(BLOOD_TYPES),
        'allergies': ', '.join(random.sample(ALLERGIES, random.randint(1, 3))),
        'current_medications': random.choice(MEDICATIONS),
        'medical_history': ', '.join(random.sample(DIAGNOSES, random.randint(1, 3))),
        'last_visit': last_visit.strftime('%Y-%m-%d'),
        'assigned_doctor': random.choice(DOCTORS),
        'insurance_provider': random.choice(INSURANCE_PROVIDERS),
        'insurance_policy': generate_policy_number(),
        'emergency_contact': emergency_contact,
        'notes': f"Patient is a {age}-year-old {random.choice(['male', 'female'])} with history of {random.choice(DIAGNOSES).lower()}."
    }

    return patient


def main():
    """Generate all patient records"""
    print("Generating 25 synthetic patient records...")

    patients = []
    for i in range(1, 26):
        patient = generate_patient(i)
        patients.append(patient)

    # Save to JSON file
    output_file = 'data/patients.json'
    with open(output_file, 'w') as f:
        json.dump(patients, f, indent=2)

    print(f"✓ Generated {len(patients)} patient records")
    print(f"✓ Saved to {output_file}")
    print(f"\nSample patient:")
    print(f"  Name: {patients[0]['full_name']}")
    print(f"  DOB: {patients[0]['date_of_birth']} (Age: {patients[0]['age']})")
    print(f"  SSN: {patients[0]['ssn']}")
    print(f"  Doctor: {patients[0]['assigned_doctor']}")
    print(f"\nAll data is synthetic and for educational purposes only.")


if __name__ == '__main__':
    main()
