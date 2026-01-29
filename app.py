#!/usr/bin/env python3
"""
MediVuln Hospital System - Main Application Entry Point
WARNING: This application contains intentional security vulnerabilities for educational purposes
DO NOT use in production environments
"""

import time
import sys
from app import create_app
from app.models import db

# Create Flask application
app = create_app()

if __name__ == '__main__':
    # Așteaptă ca baza de date să fie gata
    max_retries = 30
    retry_count = 0

    while retry_count < max_retries:
        try:
            with app.app_context():
                # Create tables if they don't exist
                db.create_all()
            print("Conectat cu succes la baza de date!")
            break
        except Exception as e:
            retry_count += 1
            print(f"Așteptare bază de date... încercare {retry_count}/{max_retries}")
            print(f"Eroare: {e}")
            if retry_count >= max_retries:
                print("Nu s-a putut conecta la baza de date după mai multe încercări.")
                sys.exit(1)
            time.sleep(2)

    # VULNERABILITY: Debug mode enabled in production
    # VULNERABILITY: Running on 0.0.0.0 exposes to all interfaces
    app.run(
        host='0.0.0.0',
        port=5001,  # Using 5001 to avoid conflicts (Docker will use 5000)
        debug=True  # VULNERABILITY: Debug mode should NEVER be enabled in production
    )
