# 🏥 MediVuln Hospital System - Security Testing Lab

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.8-green.svg)](https://www.python.org/)

A deliberately vulnerable hospital patient records web application designed for **security testing education**.

## ⚠️ CRITICAL WARNING

This application contains **INTENTIONAL SECURITY VULNERABILITIES** for educational purposes.

### ❌ DO NOT:
- Deploy in production environments
- Expose to the internet
- Use with real patient data
- Test on systems without authorization
- Use for malicious purposes

### ✅ DO:
- Run in isolated, local environments only
- Use for authorized security testing training
- Practice ethical hacking techniques
- Learn secure coding practices
- Document findings professionally

**Unauthorized access to computer systems is illegal under the Computer Fraud and Abuse Act (CFAA) and similar laws worldwide.**

---

## 📋 Overview

MediVuln Hospital System is a Flask-based web application that simulates a hospital patient records management system with **12 critical security vulnerabilities** across:

- **Container Security** (4 vulnerabilities)
- **Application Security** (6 vulnerabilities)
- **Data Exposure** (2 vulnerabilities)

### MVP Vulnerabilities

| Category | Vulnerability | Severity |
|----------|---------------|----------|
| Container | Running as root | HIGH |
| Container | Privileged container | CRITICAL |
| Container | Exposed database port | HIGH |
| Container | Secrets in ENV variables | MEDIUM |
| Application | SQL Injection (Login) | CRITICAL |
| Application | SQL Injection (Search) | CRITICAL |
| Application | Insecure Direct Object Reference (IDOR) | HIGH |
| Application | Reflected XSS | HIGH |
| Application | Broken Access Control (API) | CRITICAL |
| Data | Hardcoded credentials | HIGH |
| Data | Unmasked SSN | MEDIUM |

---

## 🚀 Quick Start

### Prerequisites

- **Docker** and **Docker Compose** installed
- **Web browser** (Chrome/Firefox recommended)
- **(Optional)** Security testing tools: Burp Suite, sqlmap, nmap

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd HospitalCyberAtack

# Start the application with Docker
docker-compose up --build

# Wait for "Running on http://0.0.0.0:5001" message
# Application available at: http://localhost:5000
```

### Default Credentials

| Username | Password  | Role   |
|----------|-----------|--------|
| admin    | admin     | Admin  |
| doctor   | doctor123 | Doctor |
| nurse    | nurse123  | Nurse  |

---

## 🎯 Testing the Vulnerabilities

### Quick Tests

**1. SQL Injection (Login Bypass)**
```
Username: admin' OR '1'='1'--
Password: anything
→ Successfully logged in as admin!
```

**2. IDOR (Access Other Patients)**
```
1. Login as nurse
2. Visit: /patient/1
3. Change to: /patient/2, /patient/3, etc.
→ Access all patient records!
```

**3. XSS (Reflected)**
```
1. Login
2. Search: <script>alert('XSS')</script>
→ JavaScript executes!
```

**4. API Without Auth**
```bash
curl http://localhost:5000/api/patients
→ Returns all patient data (no login required)!
```

**5. Exposed Database**
```bash
mysql -h localhost -P 3306 -u hospital_admin -pHospital123!
→ Direct database access!
```

For detailed testing instructions, see [`testing_guides/MVP_QUICK_START.md`](testing_guides/MVP_QUICK_START.md).

---

## 📚 Documentation

| Document | Description |
|----------|-------------|
| [MVP Quick Start](testing_guides/MVP_QUICK_START.md) | Step-by-step vulnerability testing guide |
| [Application Vulnerabilities](testing_guides/02_application_vulnerabilities.md) | Detailed application security testing |
| [Findings Template](testing_guides/06_findings_template.md) | Professional vulnerability reporting template |
| [Setup Guide](documentation/SETUP.md) | Detailed installation and configuration |

---

## 🏗️ Project Structure

```
HospitalCyberAtack/
├── app/                    # Flask application
│   ├── models.py          # Database models (vulnerable)
│   ├── routes.py          # Vulnerable endpoints
│   ├── auth.py            # SQL injection vulnerable login
│   ├── config.py          # Hardcoded secrets
│   └── templates/         # HTML templates
├── data/
│   ├── patients.json      # 25 synthetic patient records
│   └── init_db.py         # Database initialization
├── testing_guides/        # Security testing documentation
├── docker-compose.yml     # Vulnerable Docker config
├── Dockerfile             # Vulnerable container image
└── README.md              # This file
```

---

## 🔧 Architecture

```
┌─────────────────────────────────────────┐
│          Docker Host (Local)            │
│                                         │
│  ┌────────────┐      ┌──────────────┐  │
│  │ Flask App  │      │    MySQL     │  │
│  │ Port: 5000 │─────>│  Port: 3306  │  │
│  │ Privileged │      │ (Exposed!)   │  │
│  └────────────┘      └──────────────┘  │
│                                         │
└─────────────────────────────────────────┘
```

---

## 🎓 Learning Objectives

After completing this lab, you will be able to:

- ✅ Exploit SQL injection to bypass authentication
- ✅ Enumerate and access unauthorized data via IDOR
- ✅ Execute XSS attacks and understand their impact
- ✅ Identify and exploit broken access control
- ✅ Assess container security misconfigurations
- ✅ Access exposed databases and services
- ✅ Document vulnerabilities professionally
- ✅ Understand remediation strategies
- ✅ Use penetration testing tools (Burp Suite, sqlmap, nmap)

---

## 🛠️ Tools You'll Use

- **Burp Suite Community** - HTTP proxy and testing
- **curl** - API testing
- **sqlmap** - Automated SQL injection
- **Docker CLI** - Container inspection
- **MySQL Client** - Direct database access
- **Browser DevTools** - Request inspection

---

## 🔒 Security Best Practices (What NOT to Do)

This application demonstrates what happens when you:

❌ Use string formatting for SQL queries
❌ Store passwords in plaintext
❌ Run containers as root
❌ Expose database ports
❌ Hardcode credentials
❌ Skip input validation
❌ Disable security features (CSRF, CSP)
❌ Return verbose error messages
❌ Skip access control checks

**Learn from these mistakes to build secure applications!**

---

## 🤝 Contributing

This is an educational project. Contributions welcome:

- Additional vulnerabilities
- More testing guides
- Tool integrations
- Documentation improvements

Please ensure all contributions maintain the educational focus and include proper documentation.

---

## 📖 Further Learning

### Recommended Resources

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **PortSwigger Web Security Academy**: https://portswigger.net/web-security
- **OWASP WebGoat**: https://owasp.org/www-project-webgoat/
- **Damn Vulnerable Web Application (DVWA)**: http://www.dvwa.co.uk/
- **HackTheBox**: https://www.hackthebox.eu/

### Next Steps

1. Complete all MVP vulnerability tests
2. Document findings using the template
3. Try the OWASP Top 10 practical exercises
4. Practice on other vulnerable applications
5. Learn secure coding practices
6. Consider security certifications (CEH, OSCP, GWAPT)

---

## 📄 License

MIT License - See LICENSE file for details.

This project is for **educational purposes only**. The author is not responsible for misuse.

---

## ⚡ Support

For questions or issues:

1. Check the [documentation](documentation/)
2. Review [testing guides](testing_guides/)
3. Open an issue on GitHub

---

## 🙏 Acknowledgments

Built for security education. Inspired by:
- OWASP Foundation
- WebGoat Project
- DVWA
- Security research community

**Remember: Use your knowledge responsibly. Always get authorization before testing systems.**

---

**Happy Ethical Hacking! 🎓🔐**
