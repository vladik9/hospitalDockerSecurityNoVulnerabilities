"""
Application routes
WARNING: Contains MULTIPLE critical security vulnerabilities for educational purposes
"""

from flask import current_app as app, render_template, request, redirect, url_for, session, jsonify
from app.models import db, Patient
from app.auth import check_login, is_logged_in, logout_user, require_login


@app.route('/')
def index():
    """
    Landing page
    VULNERABILITY: Version information disclosure
    """
    return render_template('index.html',
                         system_name='MediVuln Hospital System',
                         version='1.0.0',  # VULNERABILITY: Exposes version info
                         flask_version='2.0.1')


@app.route('/login', methods=['GET', 'POST'])
def login():
    """
    Login page

    CRITICAL VULNERABILITY: SQL Injection
    Payloads to test:
    - Username: admin' OR '1'='1'--
    - Username: admin'--
    - Username: ' OR '1'='1' UNION SELECT 1,2,3--
    """
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')

        # VULNERABILITY: Vulnerable to SQL injection
        # The check_login function uses string formatting instead of parameterized queries
        try:
            if check_login(username, password):
                return redirect(url_for('dashboard'))
            else:
                error = 'Invalid credentials. Please try again.'
                return render_template('login.html', error=error)
        except Exception as e:
            # VULNERABILITY: Verbose error messages expose internal details
            return render_template('login.html', error=f'Database error: {str(e)}')

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout current user"""
    logout_user()
    return redirect(url_for('index'))


@app.route('/dashboard')
@require_login
def dashboard():
    """
    Dashboard page

    VULNERABILITY: Displays recent patients without proper authorization checks
    """
    # Get recent patients
    # VULNERABILITY: No role-based access control
    patients = Patient.query.limit(5).all()

    return render_template('dashboard.html',
                         username=session.get('username'),
                         role=session.get('role'),
                         patients=patients)


@app.route('/patients')
@require_login
def patients_list():
    """
    List all patients

    VULNERABILITY: No pagination, returns all records
    VULNERABILITY: No role-based filtering
    """
    patients = Patient.query.all()
    return render_template('patients.html', patients=patients)


@app.route('/patient/<int:patient_id>')
@require_login
def patient_detail(patient_id):
    """
    View patient details

    SECURE: IDOR protection with authorization checks
    """
    from app.auth import user_can_access_patient
    from flask import abort

    # SECURE: Check if user has permission to access this patient
    if not user_can_access_patient(session.get('user_id'), patient_id):
        abort(403, description="You do not have permission to access this patient record")

    patient = Patient.query.get_or_404(patient_id)

    return render_template('patient_detail.html',
                         patient=patient,
                         role=session.get('role'))


@app.route('/search')
@require_login
def search():
    """
    Search patients using secure ORM queries

    SECURE: No SQL injection, input sanitized
    """
    import bleach
    from sqlalchemy import or_

    query = request.args.get('q', '')
    results = []
    error = None

    if query:
        try:
            # SECURE: Sanitize input to prevent XSS
            query_sanitized = bleach.clean(query, tags=[], strip=True)

            # SECURE: Use SQLAlchemy ORM with parameterized queries
            results = Patient.query.filter(
                or_(
                    Patient.full_name.ilike(f'%{query_sanitized}%'),
                    Patient.medical_history.ilike(f'%{query_sanitized}%')
                )
            ).all()

        except Exception as e:
            # SECURE: Generic error message, log the actual error
            error = "An error occurred during search. Please try again."
            app.logger.error(f"Search error for user {session.get('username')}: {str(e)}")

    # SECURE: Sanitized query passed to template
    return render_template('search.html',
                         query=bleach.clean(query, tags=[], strip=True) if query else '',
                         results=results,
                         error=error)


@app.route('/api/patients')
@require_api_auth
@require_role('admin', 'doctor')
def api_patients():
    """
    API endpoint to list all patients

    SECURE: Requires authentication and proper role
    """
    from app.auth import require_api_auth, require_role

    patients = Patient.query.all()
    # Use mask_sensitive=True to mask SSN data
    patient_list = [p.to_dict() for p in patients]

    return jsonify({
        'success': True,
        'count': len(patient_list),
        'patients': patient_list
    })


@app.route('/api/patient/<int:patient_id>')
@require_api_auth
def api_patient_detail(patient_id):
    """
    API endpoint for single patient

    SECURE: Requires authentication and authorization
    """
    from app.auth import user_can_access_patient
    from flask import abort

    # SECURE: Check if user has permission to access this patient
    if not user_can_access_patient(session.get('user_id'), patient_id):
        abort(403, description="You do not have permission to access this patient record")

    patient = Patient.query.get_or_404(patient_id)

    return jsonify({
        'success': True,
        'patient': patient.to_dict()
    })


@app.route('/api/search')
@require_api_auth
def api_search():
    """
    API search endpoint

    SECURE: Requires authentication, no SQL injection
    """
    import bleach

    query = request.args.get('q', '')

    if not query:
        return jsonify({'success': False, 'error': 'No search query provided'}), 400

    try:
        # SECURE: Sanitize input
        query_sanitized = bleach.clean(query, tags=[], strip=True)

        # SECURE: Use ORM with parameterized queries
        patients = Patient.query.filter(
            Patient.full_name.ilike(f'%{query_sanitized}%')
        ).all()

        patient_list = [p.to_dict() for p in patients]

        return jsonify({
            'success': True,
            'query': query_sanitized,
            'count': len(patient_list),
            'results': patient_list
        })

    except Exception as e:
        # SECURE: Generic error message
        app.logger.error(f"API search error: {str(e)}")
        return jsonify({
            'success': False,
            'error': 'An error occurred during search'
        }), 500


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """
    404 error handler

    VULNERABILITY: Exposes internal paths in error messages
    """
    return render_template('error.html',
                         error_code=404,
                         error_message='Page not found',
                         error_details=str(error)), 404


@app.errorhandler(500)
def internal_error(error):
    """
    500 error handler

    VULNERABILITY: Exposes stack traces in debug mode
    """
    return render_template('error.html',
                         error_code=500,
                         error_message='Internal server error',
                         error_details=str(error)), 500
