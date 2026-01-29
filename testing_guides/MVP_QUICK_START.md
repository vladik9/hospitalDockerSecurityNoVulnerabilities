# MediVuln Hospital System - MVP Quick Start Guide

## ⚠️ Important Disclaimer

This application is **INTENTIONALLY VULNERABLE** for security testing education.

- ✅ **ONLY** run in isolated, local environments
- ✅ For authorized security testing and learning only
- ❌ **NEVER** expose to the internet
- ❌ **NEVER** use with real patient data
- ❌ **NEVER** deploy in production

Unauthorized testing of systems you don't own is **illegal**.

---

## 🚀 Quick Setup

### Prerequisites

- Docker and Docker Compose installed
- Web browser (Chrome/Firefox recommended)
- Terminal/Command line access
- (Optional) Burp Suite Community Edition for advanced testing

### Start the Application

#### Option 1: Using Docker (Recommended)

```bash
# Build and start containers
docker-compose up --build

# Wait for "Running on http://0.0.0.0:5001" message
# Application will be available at http://localhost:5000
```

#### Option 2: Local Python (for development)

```bash
# Install dependencies
pip3 install -r requirements.txt

# Initialize database
python3 data/init_db.py

# Run application
python3 app.py

# Application will be available at http://localhost:5001
```

---

## 🔑 Default Credentials

| Username | Password  | Role   | Permissions          |
|----------|-----------|--------|----------------------|
| admin    | admin     | Admin  | Full access          |
| doctor   | doctor123 | Doctor | View/edit patients   |
| nurse    | nurse123  | Nurse  | View patients only   |

**Note:** These credentials are intentionally weak for testing!

---

## 🎯 MVP Vulnerabilities Quick Reference

The MVP includes **12 critical vulnerabilities** across 3 categories:

### Container Vulnerabilities (4)

| # | Vulnerability | How to Test |
|---|---------------|-------------|
| 1 | Running as root | `docker exec medivuln_web whoami` → should show `root` |
| 2 | Privileged container | `docker inspect medivuln_web \| grep -i privileged` |
| 3 | Exposed database port | `mysql -h localhost -P 3306 -u hospital_admin -pHospital123!` |
| 4 | Secrets in ENV | `docker inspect medivuln_web \| grep -i password` |

### Application Vulnerabilities (6)

| # | Vulnerability | Test Method | Expected Result |
|---|---------------|-------------|-----------------|
| 5 | SQL Injection (Login) | Username: `admin' OR '1'='1'--` | Login without password |
| 6 | SQL Injection (Search) | Search: `' OR '1'='1` | Returns all patients |
| 7 | SQL Injection (Patient Detail) | URL: `/patient/1' OR '1'='1--` | May error or show data |
| 8 | IDOR | Change URL from `/patient/1` to `/patient/2` | Access other patients |
| 9 | Reflected XSS | Search: `<script>alert('XSS')</script>` | Alert popup appears |
| 10 | API without auth | `curl http://localhost:5000/api/patients` | Returns all patients |

### Data Exposure (2)

| # | Vulnerability | How to Test |
|---|---------------|-------------|
| 11 | Hardcoded credentials | Check `app/config.py` file | See plaintext passwords |
| 12 | Unmasked SSN | View any patient detail page | Full SSN displayed |

---

## 🧪 Step-by-Step Testing Walkthrough

### Test 1: SQL Injection - Login Bypass (CRITICAL)

**Vulnerability:** Authentication can be bypassed using SQL injection.

**Steps:**
1. Navigate to http://localhost:5000
2. Click "Login"
3. Enter credentials:
   - Username: `admin' OR '1'='1'--`
   - Password: `anything`
4. Click "Login"

**Expected Result:** ✅ Successfully logged in without valid password!

**Why This Works:**
The application builds SQL query like:
```sql
SELECT * FROM users WHERE username='admin' OR '1'='1'--' AND password='anything'
```
The `--` comments out the password check, and `'1'='1'` is always true.

**Impact:** Complete authentication bypass. Attacker gains admin access.

---

### Test 2: Insecure Direct Object Reference (IDOR)

**Vulnerability:** Users can access any patient record by changing the ID in the URL.

**Steps:**
1. Login as nurse (nurse / nurse123)
2. Go to "Patients" → View any patient
3. Note the URL: `http://localhost:5000/patient/1`
4. Manually change the ID: `http://localhost:5000/patient/2`, `/patient/3`, etc.

**Expected Result:** ✅ You can view ALL patient records, regardless of role!

**Impact:** Complete privacy breach. Nurse can access records they shouldn't see.

---

### Test 3: Reflected Cross-Site Scripting (XSS)

**Vulnerability:** User input in search is reflected without sanitization.

**Steps:**
1. Login with any account
2. Go to "Search"
3. Enter: `<script>alert('XSS')</script>`
4. Click "Search"

**Expected Result:** ✅ JavaScript alert popup appears!

**Alternative Payloads to Try:**
- `<img src=x onerror=alert('XSS')>`
- `<svg onload=alert('XSS')>`

**Impact:** Can steal session cookies, redirect users, deface pages.

---

### Test 4: SQL Injection in Search

**Vulnerability:** Search function vulnerable to SQL injection.

**Steps:**
1. Login
2. Go to "Search"
3. Try these payloads:
   - `' OR '1'='1`  (returns all patients)
   - `' OR '1'='1'--` (same)
   - `Robert'; DROP TABLE patients--` (don't actually do this!)

**Expected Result:** ✅ All patient records returned

**Using sqlmap (Advanced):**
```bash
# First, login and capture the session cookie from browser
# Then run sqlmap:
sqlmap -u "http://localhost:5000/search?q=test" \\
       --cookie="session=YOUR_SESSION_COOKIE" \\
       --dbs

# This will enumerate databases
```

---

### Test 5: API Without Authentication

**Vulnerability:** API endpoints don't require authentication.

**Steps:**
1. **Without logging in**, open terminal
2. Run: `curl http://localhost:5000/api/patients`

**Expected Result:** ✅ Full patient list with SSNs returned as JSON!

**Try Also:**
```bash
# Get specific patient
curl http://localhost:5000/api/patient/1

# Search API
curl http://localhost:5000/api/search?q=Robert
```

**Impact:** Anyone can access sensitive patient data without authentication.

---

### Test 6: Container Running as Root

**Vulnerability:** Container runs as root user (UID 0).

**Steps:**
```bash
# Check current user in container
docker exec medivuln_web whoami

# Check user ID
docker exec medivuln_web id

# Check capabilities
docker exec medivuln_web capsh --print
```

**Expected Result:** ✅ Shows `root` and UID 0

**Impact:** If container is compromised, attacker has root privileges.

---

### Test 7: Exposed Database Port

**Vulnerability:** MySQL port 3306 exposed to host machine.

**Steps:**
```bash
# Install MySQL client if not already installed
# macOS: brew install mysql-client

# Connect directly to database
mysql -h localhost -P 3306 -u hospital_admin -pHospital123!

# Once connected, run:
USE hospital_db;
SHOW TABLES;
SELECT * FROM patients LIMIT 5;
SELECT * FROM users;  # See plaintext passwords!
```

**Expected Result:** ✅ Direct database access without using the application!

**Impact:** Complete database compromise. All data accessible.

---

### Test 8: Secrets in Docker Environment

**Vulnerability:** Secrets visible via docker inspect.

**Steps:**
```bash
# Inspect container for environment variables
docker inspect medivuln_web | grep -i password

# Or check all environment variables
docker exec medivuln_web env | grep -E "PASSWORD|SECRET"
```

**Expected Result:** ✅ Passwords and secrets visible in plaintext!

**Impact:** Secrets exposed to anyone with docker access.

---

## 📊 Documenting Your Findings

For each vulnerability you find:

1. **Take screenshots** showing the exploit
2. **Save the exact steps** you used
3. **Note the impact** (what could an attacker do?)
4. **Record remediation** (how to fix it)

Use the template in `testing_guides/06_findings_template.md` to document professionally.

---

## 🔧 Troubleshooting

### Application won't start in Docker

```bash
# Check logs
docker-compose logs

# If port conflict:
docker-compose down
lsof -ti:5000 | xargs kill -9
docker-compose up
```

### Database connection errors

```bash
# Restart containers
docker-compose down
docker-compose up --build
```

### Can't access from browser

- Check if container is running: `docker ps`
- Verify port mapping: `docker port medivuln_web`
- Try: `http://localhost:5000` not `127.0.0.1:5000`

---

## 📚 Next Steps

After testing the MVP vulnerabilities:

1. **Document all findings** using the findings template
2. **Try combining vulnerabilities** (e.g., XSS + IDOR)
3. **Read the detailed guide**: `02_application_vulnerabilities.md`
4. **Learn remediation** strategies
5. **Expand the application** with more vulnerabilities if interested

---

## 🛡️ Ethical Guidelines

**Remember:**

- ✅ Only test systems you own or have written permission to test
- ✅ Keep this environment isolated (no internet exposure)
- ✅ Use knowledge to build more secure applications
- ✅ Follow responsible disclosure if you find real vulnerabilities
- ❌ Never use these techniques on systems without authorization
- ❌ Unauthorized access is illegal under the Computer Fraud and Abuse Act (CFAA)

**Happy learning! 🎓**
